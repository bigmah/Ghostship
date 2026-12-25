"""Builds a level as a Blender scene and exports it to C for the game. Runs inside Blender:

    blender -b --python expansion/levels/<name>/build.py

A build script describes the level with this module (see expansion/kit/README.md):

    from sm64kit import *
    L = Level("demo")
    L.material("grass", tex=vanilla("textures/generic/bob_textures.05800"), tile=500)
    a = L.area(1)
    a.add("ground", box(-2000, -200, -2000, 2000, 0, 2000, "grass"))
    a.obj("MODEL_GOOMBA", "bhvGoomba", (500, 0, 300))
    L.export()

Everything is written in game space (units, y up). The scene that ends up in <name>.blend is scaled by 1/100 with z up.
"""
import json
import math
import os
import pathlib
import random
import struct
import sys
import zlib

import numpy as np

KIT = pathlib.Path(__file__).resolve().parent
REPO = KIT.parents[1]
sys.path.insert(0, str(KIT))
from mesh import *  # noqa: F401,F403,E402
from mesh import Mesh, dot, norm, cross, length, polygon_normal, triangulate  # noqa: E402
import texgen  # noqa: E402
from vanilla import vanilla_texture  # noqa: E402

import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402
from mathutils.bvhtree import BVHTree  # noqa: E402

SCALE = 0.01
ALL_ACTS = "ALL_ACTS"
LAYERS = {
    "opaque": ("LAYER_OPAQUE", "G_RM_AA_ZB_OPA_SURF"),
    "decal": ("LAYER_OPAQUE_DECAL", "G_RM_AA_ZB_OPA_DECAL"),
    "alpha": ("LAYER_ALPHA", "G_RM_AA_ZB_TEX_EDGE"),
    "transparent": ("LAYER_TRANSPARENT", "G_RM_AA_ZB_XLU_SURF"),
    "transparent_decal": ("LAYER_TRANSPARENT_DECAL", "G_RM_AA_ZB_XLU_DECAL"),
    "transparent_late": ("LAYER_TRANSPARENT_DECAL", "G_RM_AA_ZB_XLU_SURF"),
}


def to_blender(p):
    return (p[0] * SCALE, -p[2] * SCALE, p[1] * SCALE)


def from_blender(p):
    return (p[0] / SCALE, p[2] / SCALE, -p[1] / SCALE)


def vanilla(path):
    """One of the game's own textures by archive path, e.g. vanilla("textures/generic/bob_textures.05800").
    It's read from the player's archive when the game runs; nothing of it is copied into the repo."""
    return {"vanilla": path}


def from_object(ob, mat=None, scale=100, smooth=False):
    """A Blender mesh object, with its modifiers applied, as a Mesh. Anything bpy can model works: bevel, boolean,
    subdivision, skin, metaballs, sculpted noise... Material slots keep their names unless mat is given."""
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = ev.to_mesh()
    uv = me.uv_layers.active
    out = Mesh()
    k = scale * SCALE
    for f in me.polygons:
        pts = [tuple(c * k for c in from_blender(ob.matrix_world @ me.vertices[i].co)) for i in f.vertices]
        slot = me.materials[f.material_index].name if len(me.materials) > f.material_index and me.materials[f.material_index] else None
        out.face(*pts, mat=mat or slot, uv=[tuple(uv.data[i].uv) for i in f.loop_indices] if uv and uv.active_render and mat is None and slot else None,
                 smooth=smooth or f.use_smooth)
    ev.to_mesh_clear()
    return out


def to_object(mesh, name="tmp"):
    """A Mesh as a Blender object, with merged vertices, ready for modifiers. Material names become slots."""
    mats, verts, index, polys, slots = [], [], {}, [], []
    for f in mesh.faces:
        ids = []
        for p in f.pts:
            key = tuple(round(c, 2) for c in p)
            if key not in index:
                index[key] = len(verts)
                verts.append(to_blender(p))
            if index[key] not in ids:
                ids.append(index[key])
        if len(ids) >= 3:
            polys.append(ids)
            if f.mat not in mats:
                mats.append(f.mat)
            slots.append(mats.index(f.mat))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], polys)
    for m in mats:
        me.materials.append(bpy.data.materials.get(str(m)) or bpy.data.materials.new(str(m)))
    me.polygons.foreach_set("material_index", slots)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def modify(mesh, *modifiers, smooth=False):
    """Runs Blender modifiers over a Mesh: modify(m, ("BEVEL", dict(width=0.3, segments=2)), ("DECIMATE", dict(ratio=0.5))).
    Lengths inside modifiers are in Blender units: 1 = 100 game units. UVs are projected again afterwards."""
    ob = to_object(mesh)
    for i, (kind, settings) in enumerate(modifiers):
        mod = ob.modifiers.new(str(i), kind)
        for k, v in settings.items():
            setattr(mod, k, v)
    bpy.context.view_layer.update()
    out = from_object(ob, smooth=smooth)
    for f in out.faces:
        f.uv = None
        f.mat = f.mat if f.mat != "None" else None
    bpy.data.objects.remove(ob, do_unlink=True)
    return out


def boolean(a, b, operation="DIFFERENCE"):
    """a minus b (or "UNION", "INTERSECT"). Both must be closed. Cut faces take b's materials."""
    cutter = to_object(b, "cutter")
    bpy.context.view_layer.update()
    out = modify(a, ("BOOLEAN", dict(object=cutter, operation=operation, solver="EXACT", material_mode="TRANSFER")))
    bpy.data.objects.remove(cutter, do_unlink=True)
    return out


def text3d(string, size=200, depth=40, mat=None, side=None, resolution=2):
    """Solid letters standing on y = 0, centred on x, facing +z. side: material of the edges."""
    cu = bpy.data.curves.new("text", "FONT")
    cu.body, cu.size, cu.extrude, cu.align_x, cu.resolution_u = string, size * SCALE, depth * SCALE / 2, "CENTER", resolution
    ob = bpy.data.objects.new("text", cu)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.update()
    # the text lies in Blender's x/y plane: stand it up
    me, out = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(), Mesh()
    for f in me.polygons:
        pts = [me.vertices[i].co for i in f.vertices]
        pts = [(p.x / SCALE, p.y / SCALE, p.z / SCALE) for p in pts]
        out.face(*pts, mat=mat if side is None or abs(f.normal.z) > 0.7 else side)
    bpy.data.objects.remove(ob, do_unlink=True)
    return out


class Texture:
    def __init__(self, name, source):
        self.name = name
        self.path = None
        if isinstance(source, dict) and "vanilla" in source:
            self.path = source["vanilla"]
            self.pixels, self.fmt = vanilla_texture(self.path)
        else:
            if isinstance(source, (str, pathlib.Path)):
                source = texgen.read_png(source)
            self.pixels = np.clip(np.asarray(source, dtype=np.float32), 0, 1)
            if self.pixels.shape[2] == 3:
                self.pixels = np.dstack([self.pixels, np.ones(self.pixels.shape[:2], np.float32)])
            alpha = self.pixels[..., 3]
            soft = np.any((alpha > 0.06) & (alpha < 0.94))
            grey = np.allclose(self.pixels[..., 0], self.pixels[..., 1], atol=0.01) and \
                np.allclose(self.pixels[..., 1], self.pixels[..., 2], atol=0.01)
            self.fmt = "ia16" if soft and grey else "rgba32" if soft else "rgba16"
        self.h, self.w = self.pixels.shape[:2]
        for v in (self.w, self.h):
            if v & (v - 1) or v < 8 or v > 128:
                raise ValueError(f"texture {name}: {self.w}x{self.h}; sides must be 8, 16, 32, 64 or 128")
        if self.w * self.h > 64 * 64:
            raise ValueError(f"texture {name}: {self.w}x{self.h} is more than 64x64 pixels")

    def data(self):
        px = np.clip(self.pixels * 255 + 0.5, 0, 255).astype(np.uint16)
        r, g, b, a = (px[..., i] for i in range(4))
        if self.fmt == "rgba16":
            v = ((r * 31 + 127) // 255 << 11) | ((g * 31 + 127) // 255 << 6) | ((b * 31 + 127) // 255 << 1) | (a > 127)
            return v.astype(">u2").tobytes()
        if self.fmt == "ia16":
            return np.dstack([r, a]).astype(np.uint8).tobytes()
        return np.dstack([r, g, b, a]).astype(np.uint8).tobytes()


GBI_FORMATS = {
    "rgba16": ("G_IM_FMT_RGBA", "G_IM_SIZ_16b"), "rgba32": ("G_IM_FMT_RGBA", "G_IM_SIZ_32b"),
    "ia16": ("G_IM_FMT_IA", "G_IM_SIZ_16b"), "ia8": ("G_IM_FMT_IA", "G_IM_SIZ_8b"),
    "ia4": ("G_IM_FMT_IA", "G_IM_SIZ_4b"), "i8": ("G_IM_FMT_I", "G_IM_SIZ_8b"), "i4": ("G_IM_FMT_I", "G_IM_SIZ_4b"),
}


class Part:
    """One mesh object of an area or model."""

    def __init__(self, name, mesh, vis, col, room, max_edge, ao, surface):
        self.name, self.mesh, self.vis, self.col, self.room = name, mesh, vis, col, room
        self.max_edge, self.ao, self.surface = max_edge, ao, surface


class Group:
    """Shared by areas and models: a set of meshes that turns into display lists and collision."""

    def __init__(self, level, name):
        self.level, self.name, self.parts = level, name, []
        self.lights = []
        self.water_boxes = []

    def add(self, name, mesh, col=True, vis=True, room=0, max_edge=None, ao=True, surface=None):
        """Adds a mesh. col=False: no collision. vis=False: collision only. room: for indoor areas with several rooms.
        max_edge: longest edge after subdividing for lighting. surface: overrides the materials' surface type."""
        if not isinstance(mesh, Mesh):
            raise TypeError(f"{name}: expected a Mesh")
        for f in mesh.faces:
            if vis and f.mat not in self.level.materials:
                raise KeyError(f"{name}: unknown material {f.mat!r}")
        self.parts.append(Part(name, mesh.copy(), vis, col, room, max_edge, ao, surface))
        return self

    def collision(self, name, mesh, surface="SURFACE_DEFAULT", room=0):
        """Invisible collision, e.g. a death plane or an invisible wall."""
        return self.add(name, mesh, col=True, vis=False, room=room, surface=surface)

    def light(self, x, y, z, color=(1, 0.8, 0.5), radius=800, intensity=1.0, shadow=True):
        """A lamp baked into the vertex colours around it."""
        self.lights.append(((x, y, z), color, radius, intensity, shadow))
        return self


class Area(Group):
    def __init__(self, level, index):
        super().__init__(level, f"area_{index}")
        self.index = index
        self.objects = []
        self.cam_mode, self.cam_pos, self.cam_focus = "CAMERA_MODE_8_DIRECTIONS", (0, 2000, 6000), (0, 0, 0)
        self.near, self.far, self.fov = 100, 20000, 45
        self.background = ("color", (0, 0, 0))
        self.envfx_mode = "ENVFX_MODE_NONE"
        self.extra_nodes = []
        self.room_views, self.room_nodes = {}, {}
        self.fog = True

    def obj(self, model, behavior, pos, yaw=0, param=0, acts=ALL_ACTS, pitch=0, roll=0, note=""):
        """Places an object. param: number or C expression for the behavior parameter word.
        acts: "ALL_ACTS" or e.g. "ACT_1 | ACT_3"."""
        self.objects.append(dict(model=model, behavior=behavior, pos=tuple(int(round(c)) for c in pos), yaw=int(round(yaw)),
                                 pitch=int(round(pitch)), roll=int(round(roll)), param=param, acts=acts, note=note))
        return self

    def coins(self, points, acts=ALL_ACTS):
        """Single yellow coins at the given points."""
        for p in points:
            self.obj("MODEL_YELLOW_COIN", "bhvYellowCoin", p, acts=acts)
        return self

    def coin_line(self, a, b, n=5, acts=ALL_ACTS):
        return self.coins([lerp(a, b, i / (n - 1)) for i in range(n)], acts)

    def coin_ring(self, centre, r=200, n=8, acts=ALL_ACTS):
        return self.coins([(centre[0] + r * math.sin(TAU * i / n), centre[1], centre[2] + r * math.cos(TAU * i / n))
                           for i in range(n)], acts)

    def camera(self, mode, pos=(0, 2000, 6000), focus=(0, 0, 0), near=100, far=20000, fov=45):
        """The area's default camera. mode: a CAMERA_MODE_* name."""
        self.cam_mode, self.cam_pos, self.cam_focus, self.near, self.far, self.fov = mode, pos, focus, near, far, fov
        return self

    def sky(self, background):
        """background: a vanilla BACKGROUND_* name, the name given to Level.skybox(), or an (r, g, b) colour."""
        if isinstance(background, str):
            self.background = ("sky", background)
        else:
            self.background = ("color", tuple(background))
        return self

    def envfx(self, mode):
        """ENVFX_SNOW_NORMAL, ENVFX_FLOWERS, ..."""
        self.envfx_mode = mode
        return self

    def node(self, *lines, room=0):
        """Extra geo layout commands inside the camera node, or only while a room is drawn."""
        if room:
            self.room_nodes.setdefault(room, []).extend(lines)
        else:
            self.extra_nodes += lines
        return self

    def room(self, index, sees=()):
        """For indoor areas: parts added with room=index are drawn only while Mario is in this room or in one that sees it."""
        self.room_views[index] = tuple(sees)
        return self

    def water(self, x0, z0, x1, z1, y, mat=None, tile_step=1000, kind=0):
        """A box of water up to y: swimming volume plus, with mat, its surface. kind=50: poison gas."""
        x0, x1 = sorted((x0, x1)); z0, z1 = sorted((z0, z1))
        self.water_boxes.append((kind + sum(1 for w in self.water_boxes if w[0] // 50 == kind // 50), x0, z0, x1, z1, y))
        if mat:
            nx, nz = max(1, math.ceil((x1 - x0) / tile_step)), max(1, math.ceil((z1 - z0) / tile_step))
            m = Mesh()
            for i in range(nx):
                for j in range(nz):
                    xa, xb = lerp(x0, x1, i / nx), lerp(x0, x1, (i + 1) / nx)
                    za, zb = lerp(z0, z1, j / nz), lerp(z0, z1, (j + 1) / nz)
                    m.face((xa, y, zb), (xb, y, zb), (xb, y, za), (xa, y, za), mat=mat)
            self.add(f"water_{len(self.water_boxes)}", m, col=False, ao=False)
        return self


class Model(Group):
    """A separate model for objects: exported as <level>_<name>_geo and <level>_<name>_collision, around (0, 0, 0)."""

    def __init__(self, level, name, shadow=None, cull=None, billboard=False, scale=1.0, lit=False):
        super().__init__(level, name)
        self.lit = lit
        self.shadow, self.cull, self.billboard, self.scale = shadow, cull, billboard, scale


class Level:
    def __init__(self, name, folder=None, source=None):
        """name: prefix of all symbols and files. folder: output folder under levels/, source: folder of the build script
        under expansion/levels/; both are the name unless given (new rooms for a level that exists)."""
        self.name, self.folder, self.source = name, folder or name, source or name
        self.materials, self.textures = {}, {}
        self.areas, self.models = {}, {}
        self.sun_dir, self.sun_color = norm((0.45, 1.0, 0.6)), (0.62, 0.60, 0.55)
        self.ambient, self.ground = (0.52, 0.54, 0.60), (0.40, 0.38, 0.36)
        self.ao, self.ao_dist, self.shadow = 0.55, 900, 0.45
        self.max_edge = 700
        self.ceiling_inset = 0                                  # units by which ceilings end before the floor above them (see README)
        self.fog_def = None
        self.skyboxes = {}
        self.raw_c = []

    # -- description ------------------------------------------------------------------------------------------------
    def area(self, index=1):
        return self.areas.setdefault(index, Area(self, index))

    def model(self, name, **kw):
        """kw: shadow=(type, solidity, scale), cull=radius, billboard=True, scale=1.0,
        lit=True: lit while drawing instead of baked, for things that turn (uses the material tint, not face colours)"""
        if name not in self.models:
            self.models[name] = Model(self, name, **kw)
        return self.models[name]

    def texture(self, name, source):
        """source: numpy image (h, w, 3 or 4) in 0..1, a PNG path or vanilla(...). At most 64x64 (or 128x32) pixels."""
        self.textures[name] = Texture(name, source)
        return name

    def material(self, name, tex=None, tile=512, surface="SURFACE_DEFAULT", layer="opaque", tint=(1, 1, 1), shade=True,
                 alpha=1.0, fit=False, clamp=False, mirror=False, scroll=None, step=0, two_sided=False, collide=True, envmap=False,
                 force=None, fog=True, rot=0, foliage=False):
        """tex: texture name, image or vanilla(...); None is plain colour. tile: units covered by one repeat, or (u, v).
        layer: opaque, alpha (cut-out), transparent, decal, transparent_decal, transparent_late (drawn after the decals: a waterfall in
        front of shadows and pools of light, which would otherwise shine through it). shade=False: glows, ignoring light.
        fit: faces carry 0..1 UVs of the whole image. scroll: (u, v) repeats per second, in jumps of `step` repeats if given:
        a row of four bulbs with step=0.25 becomes a running light. envmap: shiny metal.
        foliage: lit from above whichever way it faces. rot: turns the texture, in degrees. collide=False: no collision. force: parameter of surfaces that take one (wind, quicksand, flowing water)."""
        if tex is not None and not isinstance(tex, str):
            tex = self.texture(name, tex)
        if tex is not None and tex not in self.textures:
            raise KeyError(f"material {name}: unknown texture {tex}")
        if layer not in LAYERS:
            raise ValueError(f"material {name}: layer {layer}")
        tile = tile if isinstance(tile, (tuple, list)) else (tile, tile)
        self.materials[name] = dict(tex=tex, tile=tuple(tile), surface=surface, layer=layer, tint=tuple(tint), shade=shade,
                                    alpha=alpha, fit=fit, clamp=clamp, mirror=mirror, scroll=scroll, step=step, two_sided=two_sided,
                                    collide=collide, envmap=envmap, force=force, fog=fog, rot=rot, foliage=foliage)
        return name

    def sun(self, direction=None, color=None, ambient=None, ground=None, ao=None, ao_dist=None, shadow=None, max_edge=None):
        """Lighting baked into the vertices. direction points at the sun. ground: light from below.
        ao: darkness of corners. shadow: darkness of sun shadows. max_edge: detail of the baked light."""
        for key, value in dict(sun_dir=norm(direction) if direction else None, sun_color=color, ambient=ambient, ground=ground,
                               ao=ao, ao_dist=ao_dist, shadow=shadow, max_edge=max_edge).items():
            if value is not None:
                setattr(self, key, value)
        return self

    def fog(self, color, start=970, end=1000):
        """color: (r, g, b) in 0..1. start/end: 0 is the near plane, 1000 the far plane (very non-linear:
        980..1000 is typical)."""
        self.fog_def = (tuple(color), start, end)
        return self

    def skybox(self, name, image):
        """A custom sky: an image (numpy or PNG path), stretched to the game's 320x240 sky. Use with area.sky(name)."""
        if isinstance(image, (str, pathlib.Path)):
            image = texgen.read_png(image)
        self.skyboxes[name] = np.clip(np.asarray(image, np.float32)[..., :3], 0, 1)
        return name

    def c(self, text):
        """Extra C code for the generated file."""
        self.raw_c.append(text)
        return self

    # -- output -----------------------------------------------------------------------------------------------------
    def export(self, blend=True):
        import exporter
        exporter.export(self, blend)
