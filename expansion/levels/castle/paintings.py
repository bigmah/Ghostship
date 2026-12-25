"""Paints the five pictures of the new courses and the one in the gallery that appears at the end: blender -b --python expansion/levels/castle/paintings.py [-- folder for previews] [names]

The paintings of the original are little rendered scenes with a painted moulding, 64 x 64. These are made the same way: a scene per
course, rendered large, scaled down to 54 x 54, sharpened, framed and written to levels/castle_inside/wing_pictures.inc.c as two halves of 64 x 32.
Everything here is in Blender's space: z up, the camera looks along +y.
"""
import math
import pathlib
import random
import sys

import bpy
import numpy as np
from mathutils import Vector

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "expansion" / "kit"))
import texgen as tg  # noqa: E402

OUT = ROOT / "levels" / "castle_inside" / "wing_pictures.inc.c"
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
PREVIEW = pathlib.Path(ARGS[0]) if ARGS else None
SIZE = 432
TAU = math.tau


def lin(c):
    r, g, b = tg.rgb(c)
    return tuple(float(v) ** 2.2 for v in (r, g, b)) + (1.0,)


def mat(color, rough=0.45, metal=0.0, emit=0.0, spec=0.5, alpha=1.0):
    m = bpy.data.materials.new("m")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(color)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = spec
    b.inputs["Alpha"].default_value = alpha
    if emit:
        b.inputs["Emission Color"].default_value = lin(color)
        b.inputs["Emission Strength"].default_value = emit
    return m


def striped(a, b, scale=6, kind="object", axis="X", rough=0.5):
    """Two colours in bands."""
    m = mat(a, rough)
    t = m.node_tree
    geo, sep, mul, fr, cmp_, mixn = (t.nodes.new(n) for n in ("ShaderNodeTexCoord", "ShaderNodeSeparateXYZ", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeMath", "ShaderNodeMix"))
    mul.operation, fr.operation, cmp_.operation = "MULTIPLY", "FRACT", "GREATER_THAN"
    mixn.data_type = "RGBA"
    if kind == "angle":  # wedges round the z axis
        at = t.nodes.new("ShaderNodeMath")
        at.operation = "ARCTAN2"
        t.links.new(geo.outputs["Object"], sep.inputs[0])
        t.links.new(sep.outputs["Y"], at.inputs[0])
        t.links.new(sep.outputs["X"], at.inputs[1])
        t.links.new(at.outputs[0], mul.inputs[0])
        mul.inputs[1].default_value = scale / TAU
    else:
        t.links.new(geo.outputs["Object"], sep.inputs[0])
        t.links.new(sep.outputs[axis], mul.inputs[0])
        mul.inputs[1].default_value = scale
    t.links.new(mul.outputs[0], fr.inputs[0])
    t.links.new(fr.outputs[0], cmp_.inputs[0])
    cmp_.inputs[1].default_value = 0.5
    t.links.new(cmp_.outputs[0], mixn.inputs["Factor"])
    mixn.inputs[6].default_value, mixn.inputs[7].default_value = lin(a), lin(b)
    t.links.new(mixn.outputs[2], t.nodes["Principled BSDF"].inputs["Base Color"])
    return m


def mottled(a, b, scale=3.0, rough=0.7, lo=0.35, hi=0.65):
    m = mat(a, rough)
    t = m.node_tree
    n, r = t.nodes.new("ShaderNodeTexNoise"), t.nodes.new("ShaderNodeValToRGB")
    n.inputs["Scale"].default_value = scale
    n.inputs["Detail"].default_value = 5
    r.color_ramp.elements[0].position, r.color_ramp.elements[1].position = lo, hi
    r.color_ramp.elements[0].color, r.color_ramp.elements[1].color = lin(a), lin(b)
    t.links.new(n.outputs[0], r.inputs[0])
    t.links.new(r.outputs[0], t.nodes["Principled BSDF"].inputs["Base Color"])
    return m


def done(m, smooth=True, rot=(0, 0, 0), scale=None):
    ob = bpy.context.object
    ob.data.materials.clear()
    ob.data.materials.append(m)
    ob.rotation_euler = [math.radians(a) for a in rot]
    if scale:
        ob.scale = scale
    if smooth:
        bpy.ops.object.shade_smooth()
    return ob


def ball(x, y, z, r, m, scale=None, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=40, ring_count=20, radius=r, location=(x, y, z))
    return done(m, scale=scale, rot=rot)


def cube(x, y, z, sx, sy, sz, m, bevel=0.05, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(x, y, z))
    ob = bpy.context.object
    ob.scale = (sx, sy, sz)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        b = ob.modifiers.new("b", "BEVEL")
        b.width, b.segments = bevel, 3
    return done(m, False, rot)


def cyl(x, y, z, r, h, m, r2=None, rot=(0, 0, 0), n=40, bevel=0.0):
    """Stands on (x, y, z) unless it's turned; then that's its middle."""
    bpy.ops.mesh.primitive_cone_add(vertices=n, radius1=r, radius2=r if r2 is None else r2, depth=h, location=(x, y, z if any(rot) else z + h / 2))
    ob = done(m, False, rot)
    if bevel:
        b = ob.modifiers.new("b", "BEVEL")
        b.width, b.segments, b.limit_method = bevel, 3, "ANGLE"
    for p in ob.data.polygons:
        p.use_smooth = len(p.vertices) == 4 and n > 12
    return ob


def ring(x, y, z, r, t, m, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=r, minor_radius=t, major_segments=64, minor_segments=12, location=(x, y, z))
    return done(m, rot=rot)


def between(a, b, r, m):
    a, b = Vector(a), Vector(b)
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=r, depth=(b - a).length, location=(a + b) / 2)
    ob = done(m)
    ob.rotation_mode = "QUATERNION"
    ob.rotation_quaternion = (b - a).to_track_quat("Z", "Y")
    return ob


def curve(pts, r, m, closed=False):
    c = bpy.data.curves.new("c", "CURVE")
    c.dimensions, c.bevel_depth, c.bevel_resolution = "3D", r, 3
    s = c.splines.new("NURBS")
    s.points.add(len(pts) - 1)
    for p, q in zip(s.points, pts):
        p.co = (*q, 1)
    s.use_cyclic_u, s.use_endpoint_u, s.order_u = closed, True, 4
    ob = bpy.data.objects.new("c", c)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(m)
    return ob


def text(string, x, y, z, size, m, rot=(90, 0, 0), depth=0.05):
    bpy.ops.object.text_add(location=(x, y, z))
    ob = bpy.context.object
    d = ob.data
    d.body, d.size, d.extrude, d.align_x, d.align_y, d.offset = string, size, depth, "CENTER", "CENTER", 0.03
    return done(m, False, rot)


def hill(fn, x0, x1, y0, y1, m, n=70):
    vs, fs = [], []
    for j in range(n + 1):
        for i in range(n + 1):
            x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * j / n
            vs.append((x, y, fn(x, y)))
    for j in range(n):
        for i in range(n):
            a = j * (n + 1) + i
            fs.append((a, a + 1, a + n + 2, a + n + 1))
    me = bpy.data.meshes.new("h")
    me.from_pydata(vs, [], fs)
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new("h", me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(m)
    return ob


def backdrop(img, y, z=0.0, w=30.0):
    """A painted sky on a wall behind the scene, unaffected by light. img: h x w x 3, top row first."""
    h, wpx = img.shape[:2]
    im = bpy.data.images.new("sky", wpx, h, float_buffer=False)
    px = np.ones((h, wpx, 4), np.float32)
    px[..., :3] = np.clip(img, 0, 1)[::-1]
    im.pixels = px.ravel()
    m = bpy.data.materials.new("sky")
    m.use_nodes = True
    t = m.node_tree
    t.nodes.clear()
    tex, em, o = t.nodes.new("ShaderNodeTexImage"), t.nodes.new("ShaderNodeEmission"), t.nodes.new("ShaderNodeOutputMaterial")
    tex.image = im
    t.links.new(tex.outputs[0], em.inputs[0])
    t.links.new(em.outputs[0], o.inputs[0])
    bpy.ops.mesh.primitive_plane_add(size=w, location=(0, y, z), rotation=(math.radians(90), 0, 0))
    ob = bpy.context.object
    ob.data.materials.append(m)
    ob.visible_diffuse = ob.visible_glossy = ob.visible_shadow = False
    return ob


def lamp(kind, loc, energy, color="#ffffff", size=1.0, target=(0, 0, 0)):
    d = bpy.data.lights.new("l", kind)
    d.energy, d.color = energy, lin(color)[:3]
    if kind == "SUN":
        d.angle = size
    elif kind == "AREA":
        d.size = size
    else:
        d.shadow_soft_size = size
    ob = bpy.data.objects.new("l", d)
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.collection.objects.link(ob)


def begin(world, strength=1.0, eye=(0, -10, 2), look=(0, 0, 1.5), lens=50):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    s.cycles.samples, s.cycles.use_denoising = 96, False
    s.cycles.device = "CPU"
    s.render.threads_mode, s.render.threads = "FIXED", 6
    s.render.resolution_x = s.render.resolution_y = SIZE
    s.view_settings.view_transform = "Standard"
    s.world = bpy.data.worlds.new("w")
    s.world.use_nodes = True
    bg = s.world.node_tree.nodes.get("Background") or s.world.node_tree.nodes.new("ShaderNodeBackground")
    bg.inputs[0].default_value, bg.inputs[1].default_value = lin(world), strength
    if not bg.outputs[0].links:
        o = s.world.node_tree.nodes.get("World Output") or s.world.node_tree.nodes.new("ShaderNodeOutputWorld")
        s.world.node_tree.links.new(bg.outputs[0], o.inputs[0])
    cam = bpy.data.cameras.new("cam")
    cam.lens, cam.clip_end = lens, 500
    ob = bpy.data.objects.new("cam", cam)
    ob.location = eye
    ob.rotation_euler = (Vector(look) - Vector(eye)).to_track_quat("-Z", "Y").to_euler()
    s.collection.objects.link(ob)
    s.camera = ob


def render(path):
    s = bpy.context.scene
    s.render.filepath, s.render.image_settings.file_format = str(path), "PNG"
    s.render.image_settings.color_mode = "RGB"
    bpy.ops.render.render(write_still=True)
    return tg.read_png(str(path))[..., :3]


# -- the scenes -----------------------------------------------------------------------------------------------------
def toybox():
    """A toy train runs past a castle of alphabet blocks, by night, in a child's room."""
    begin("#6a5a9a", 0.55, eye=(-1.2, -10.5, 2.9), look=(0.0, 0, 2.12), lens=48)
    paper = tg.sky_gradient("#23327a", "#3a55b0", "#7f7fd0", w=256, h=256)
    for cx, cy, k in ((0.70, 0.52, 1.0), (0.30, 0.56, 0.8)):
        for dx, dy, rr in ((-0.05, 0.01, 0.030), (-0.015, -0.012, 0.042), (0.03, -0.002, 0.036), (0.062, 0.014, 0.022)):
            paper = tg.draw(paper, tg.mask_circle(256, 256, cx + dx * k, cy + dy * k, rr * k), "#a9b4ee")
    for x, y, r in ((0.30, 0.30, 0.03), (0.44, 0.22, 0.018), (0.62, 0.27, 0.035), (0.71, 0.40, 0.018), (0.52, 0.36, 0.014), (0.36, 0.42, 0.014), (0.25, 0.42, 0.018)):
        paper = tg.draw(paper, tg.mask_poly(256, 256, tg.star_points(x, y, r, 0.45)), "#ffe36a")
    paper = tg.draw(paper, tg.mask_circle(256, 256, 0.395, 0.335, 0.05), "#fff6cf")
    paper = tg.draw(paper, tg.mask_circle(256, 256, 0.420, 0.322, 0.042), "#2f47a0")
    backdrop(paper, 9, 3, 26)
    floor = striped("#c07a3a", "#a9662c", 0.55, axis="X", rough=0.35)
    cube(0, 0, -0.1, 40, 17, 0.2, floor, 0)
    red, blue, yellow, green = mat("#e02a20", 0.3), mat("#2468e0", 0.3), mat("#ffc21a", 0.3), mat("#28a83c", 0.3)
    cream, wood, dark = mat("#fff0d0", 0.45), mat("#d99a55", 0.5), mat("#33303a", 0.35)

    def block(x, y, z, s, body, letter, turn=0):
        cube(x, y, z + s / 2, s, s, s, body, s * 0.09, (0, 0, turn))
        for k in (0, 90):  # front and right-hand face
            a = math.radians(turn + k)
            nx, ny = math.sin(a), -math.cos(a)
            cx, cy = x + nx * s * 0.5, y + ny * s * 0.5
            cube(cx, cy, z + s / 2, s * 0.76, 0.05, s * 0.76, cream, 0.02, (0, 0, turn + k))
            text(letter, cx + nx * 0.03, cy + ny * 0.03, z + s / 2 - 0.02, s * 0.92, body, (90, 0, turn + k), 0.05)

    s = 1.55
    block(-2.6, 2.6, 0, s, blue, "S", -8)
    block(-0.9, 2.7, 0, s, red, "M", 6)
    block(0.85, 2.5, 0, s, green, "6", -5)
    block(2.6, 2.8, 0, s, yellow, "4", 10)
    block(-1.75, 2.7, s, s, yellow, "B", 7)
    block(1.7, 2.7, s, s, blue, "A", -9)
    block(0.0, 2.8, s, s, red, "C", 3)
    block(0.0, 2.8, 2 * s, s * 0.95, green, "K", -8)
    cyl(0.0, 2.8, 3 * s - 0.08, 0.85, 1.35, red, 0.0)
    cyl(-1.75, 2.7, 2 * s, 0.72, 1.1, blue, 0.0)
    cyl(1.7, 2.7, 2 * s, 0.72, 1.1, yellow, 0.0)
    between((0, 2.8, 3 * s + 1.1), (0, 2.8, 3 * s + 2.0), 0.035, dark)
    cube(0.33, 2.8, 3 * s + 1.78, 0.62, 0.05, 0.38, yellow, 0.0)
    # track and train
    for i in range(16):
        cube(-6 + i * 0.8, -1.35 + 0.012 * (i - 7) ** 2, 0.06, 0.26, 1.7, 0.12, wood, 0.03)
    for off in (-0.55, 0.55):
        curve([(-7 + i, -1.35 + off + 0.0187 * (i - 6.5) ** 2 * 0.99, 0.17) for i in range(14)], 0.06, mat("#c0c4cc", 0.25, 0.8))
    e = -1.35
    cube(-0.2, e, 0.62, 3.0, 1.15, 0.32, red, 0.08)
    cyl(0.35, e, 1.28, 0.55, 2.0, blue, rot=(0, 90, 0), bevel=0.06)
    ring(1.35, e, 1.28, 0.50, 0.08, yellow, (0, 90, 0))
    ring(0.2, e, 1.28, 0.55, 0.05, yellow, (0, 90, 0))
    ball(1.38, e, 1.28, 0.42, dark, (0.35, 1, 1))
    cyl(0.85, e, 1.75, 0.19, 0.55, yellow, 0.34, bevel=0.03)
    ball(0.05, e, 1.88, 0.24, yellow)
    cube(-1.15, e, 1.42, 1.0, 1.2, 1.35, red, 0.08)
    cube(-1.15, e, 2.17, 1.3, 1.45, 0.18, blue, 0.07)
    cube(-1.15, e - 0.6, 1.62, 0.55, 0.05, 0.5, mat("#ffe9a0", 0.4, emit=1.6), 0.03)
    for x, r in ((-1.15, 0.52), (0.05, 0.38), (0.95, 0.38)):
        cyl(x, e - 0.62, r + 0.12, r, 0.2, yellow, rot=(90, 0, 0), bevel=0.04)
        cyl(x, e - 0.70, r + 0.12, r * 0.42, 0.2, red, rot=(90, 0, 0), bevel=0.03)
    cube(1.55, e, 0.45, 0.5, 1.2, 0.3, yellow, 0.1, (0, 25, 0))
    for x, body in ((-3.4, green),):
        cube(x, e + 0.12, 0.78, 1.9, 1.15, 0.8, body, 0.08)
        for dx in (-0.55, 0.55):
            cyl(x + dx, e - 0.5, 0.46, 0.34, 0.2, yellow, rot=(90, 0, 0), bevel=0.04)
        for dx, dz, m in ((-0.5, 1.35, red), (0.1, 1.42, yellow), (0.55, 1.3, blue)):
            ball(x + dx, e + 0.1, dz, 0.36, m)
    for x, y, z, r in ((0.95, e, 2.75, 0.27), (0.62, e + 0.1, 3.18, 0.35), (0.15, e + 0.2, 3.62, 0.42)):
        ball(x, y, z, r, mat("#f4f4ff", 0.9))
    ball(3.6, -0.6, 0.62, 0.62, striped("#e02a20", "#fff3dc", 3, "angle"), rot=(50, 20, 0))
    lamp("AREA", (-5, -8, 9), 1500, "#ffd9a0", 3, (0, 0, 1))
    lamp("AREA", (7, 0, 7), 500, "#ff9f58", 3, (0, 1, 1))
    lamp("AREA", (0, 6, 9), 420, "#9fb4ff", 4, (0, 2, 2))
    return dict(frame="#d99a1c", sat=1.12, contrast=1.10, gain=1.04)


def windmill():
    """The mill on its hill against the setting sun, pumpkins in front."""
    begin("#c98a72", 0.62, eye=(0.2, -13, 1.9), look=(0.15, 0, 3.0), lens=46)
    sky = tg.sky_gradient("#6a4a9c", "#c25a86", "#f47f4e", "#ffc24e", "#fff0a0", w=300, h=300)
    x, y = tg.grid(300, 300)
    d = np.hypot(x - 0.61, y - 0.575)
    sky = tg.mix(sky, tg.solid(300, 300, "#fff7c8"), np.clip(1 - d / 0.16, 0, 1) ** 1.5 * 0.9)
    sky = tg.draw(sky, tg.mask_circle(300, 300, 0.61, 0.575, 0.045), "#fffce8")
    cl = tg.fbm(300, 300, 3, 5, 12)
    streak = np.clip((tg.noise(300, 300, 3, 5, cells_y=16) * 0.55 + cl * 0.6 - 0.60) * 5, 0, 1) * np.clip((0.6 - y) * 6, 0, 1)
    sky = tg.mix(sky, tg.ramp(np.clip(y * 1.7 - 0.25, 0, 1), "#8c5aa4", "#ff9a78", "#ffe0a0"), streak * 0.75)
    backdrop(sky, 40, 6, 56)
    grass = mottled("#8a8a24", "#c8962c", 1.3, lo=0.4, hi=0.62)
    far = mottled("#a65a3c", "#d07a3a", 1.2)
    hill(lambda x, y: 1.4 * math.sin(x * 0.35 + 1) + 0.8 * math.sin(x * 0.7) + 1.2, -18, 18, 17, 24, mat("#8a5478", 0.9))
    hill(lambda x, y: 1.1 * math.sin(x * 0.5 + 2.6) + 0.35, -14, 14, 9, 15, far)
    base = lambda x, y: 2.35 * math.exp(-((x + 0.9) ** 2) / 14 - ((y - 3) ** 2) / 16) + 0.05 * math.sin(x * 2.2) - 0.045 * max(0, -y) * 1.0
    hill(base, -12, 12, -12, 12, grass)
    # path up the hill
    path = [(1.9, -8.5), (1.3, -6.5), (1.7, -4.4), (0.9, -2.4), (-0.2, -0.6), (-0.7, 1.2)]
    m = mat("#efc98a", 0.9)
    for (ax, ay), (bx, by) in zip(path, path[1:]):
        for k in range(10):
            t = k / 10
            px, py = ax + (bx - ax) * t, ay + (by - ay) * t
            ball(px, py, base(px, py) - 0.08, 0.42 - 0.022 * (py + 8.5), m, (1, 1, 0.32))
    # mill
    mx, my, mz = -0.95, 2.6, base(-0.95, 2.6) - 0.1
    stone, wood, dark = mottled("#f2dcc0", "#cdb090", 4), mat("#8a4a22", 0.7), mat("#4a2414", 0.7)
    cyl(mx, my, mz, 1.32, 3.5, stone, 0.92, n=8)
    cyl(mx, my, mz - 0.1, 1.45, 0.6, mottled("#a08a88", "#7a6870", 5), 1.38, n=8)
    cyl(mx, my, mz + 2.0, 1.42, 0.12, wood, 1.42, n=8)
    for k in range(8):
        a = TAU * (k + 0.5) / 8
        between((mx + 1.4 * math.cos(a), my + 1.4 * math.sin(a), mz + 2.1), (mx + 1.4 * math.cos(a), my + 1.4 * math.sin(a), mz + 2.5), 0.05, wood)
    ring(mx, my, mz + 2.5, 1.4, 0.05, wood)
    cyl(mx, my, mz + 3.5, 1.12, 1.25, mat("#b8361c", 0.6), 0.12, n=8)
    cube(mx, my - 1.24, mz + 0.62, 0.62, 0.2, 1.1, dark, 0.03)
    for wx, wz in ((0.0, 1.55), (0.0, 2.95)):
        cube(mx + wx, my - 1.12 + wz * 0.06, mz + wz, 0.38, 0.2, 0.42, mat("#ffe27a", 0.5, emit=2.2), 0.02)
    hub = Vector((mx, my - 1.5, mz + 3.55))
    ball(hub.x, hub.y, hub.z, 0.24, dark)
    between(hub, hub + Vector((0, 1.0, 0)), 0.12, dark)
    cloth = mat("#fff2dc", 0.8)
    for k in range(4):
        a = math.radians(24 + 90 * k)
        u, v = Vector((math.cos(a), 0, math.sin(a))), Vector((-math.sin(a), 0, math.cos(a)))
        between(hub, hub + u * 3.05, 0.075, dark)
        c = hub + u * 1.85 + v * 0.36 + Vector((0, 0.03, 0))
        cube(c.x, c.y, c.z, 2.3, 0.05, 0.62, cloth, 0, (0, -math.degrees(a), 0))
        for i in range(6):
            p = hub + u * (0.72 + i * 0.45)
            between(p, p + v * 0.7, 0.032, dark)
        for w in (0.36, 0.68):
            between(hub + u * 0.7 + v * w, hub + u * 3.0 + v * w, 0.032, dark)
    # trees
    rng = random.Random(4)
    oranges = [mottled("#e8641a", "#ffa428", 4), mottled("#c8301c", "#f06a22", 4), mottled("#f0a01e", "#ffd048", 4)]

    def tree(x, y, s, i):
        z = base(x, y) if y < 10 else 0.5
        cyl(x, y, z - 0.1, 0.14 * s, 1.0 * s, dark, 0.10 * s)
        for _ in range(9):
            a, r = rng.random() * TAU, rng.random() * 0.55 * s
            ball(x + r * math.cos(a), y + r * math.sin(a) * 0.6, z + (1.15 + rng.random() * 0.95) * s, (0.42 + 0.2 * rng.random()) * s, oranges[i])
    for x, y, s, i in ((3.1, 2.2, 1.75, 0), (4.6, 0.4, 1.5, 1), (-4.4, 3.2, 1.5, 1), (-3.9, 0.6, 1.25, 0), (2.4, 5.2, 1.3, 2), (-5.6, 1.5, 1.7, 2), (6.0, 4, 1.8, 2)):
        tree(x, y, s, i)
    # pumpkins and a fence
    for x, y, r in ((-2.7, -6.3, 0.72), (-1.62, -6.9, 0.46), (3.35, -6.5, 0.60), (-3.6, -5.0, 0.5)):
        z = base(x, y)
        pm = mat("#f47a12", 0.4)
        for k in range(9):
            a = TAU * k / 9
            ball(x + 0.42 * r * math.cos(a), y + 0.42 * r * math.sin(a), z + r * 0.70, r * 0.62, pm, (1, 1, 1.18))
        curve([(x, y, z + r * 1.3), (x, y, z + r * 1.6), (x + 0.12, y, z + r * 1.85)], 0.075, mat("#5a7a22", 0.7))
    for i in range(5):
        x, y = 2.5 + i * 0.85, -3.4 + i * 0.25
        cube(x, y, base(x, y) + 0.38, 0.13, 0.1, 0.95, wood, 0.02)
        if i:
            for h in (0.35, 0.68):
                between((x - 0.85, y - 0.25, base(x - 0.85, y - 0.25) + h), (x, y, base(x, y) + h), 0.05, wood)
    lamp("SUN", (5, -4, 6), 3.3, "#ffd09a", 0.05, (0, 2, 1))
    lamp("SUN", (6, 14, 5), 2.4, "#ff9a4a", 0.05, (0, 2, 1))
    return dict(frame="#c86414", sat=1.12, contrast=1.06, gain=1.02)


def summit():
    """A mountain that is a cake, against a sky of candy floss."""
    begin("#ffb4d4", 0.55, eye=(0, -13, 3.0), look=(0, 0, 2.75), lens=56)
    sky = tg.sky_gradient("#4a98ee", "#5aa8f4", "#a4b8f8", "#ff9fd0", "#ffb8d8", w=300, h=300)
    for cx, cy, k in ((0.40, 0.41, 1.0), (0.665, 0.375, 0.85), (0.60, 0.50, 1.1), (0.33, 0.52, 0.9)):
        for c, off in (("#ff9ccc", 0.010), ("#ffd2ea", 0.0)):
            for dx, dy, rr in ((-0.055, 0.010, 0.026), (-0.02, -0.012, 0.040), (0.024, -0.004, 0.034), (0.06, 0.012, 0.022)):
                sky = tg.draw(sky, tg.mask_circle(300, 300, cx + dx * k, cy + dy * k + off, rr * k), c)
    backdrop(sky, 40, 7, 56)
    pink, white, mint, choc = mat("#ff6fa6", 0.35), mat("#fff6ec", 0.35), mat("#7fe0b4", 0.35), mat("#5a2a18", 0.25)
    sponge, straw, red = mottled("#f0b45a", "#d8923c", 7), mat("#e8203a", 0.25), mat("#e4142c", 0.25)
    ground = mat("#ff9cc4", 0.55)
    hill(lambda x, y: 0.22 * math.sin(x * 0.9) + 0.18 * math.cos(y * 0.8) - 0.35, -16, 16, -12, 20, ground)
    rng = random.Random(7)
    z = -0.2
    for r, h, ice, trim in ((3.05, 1.45, pink, white), (2.25, 1.35, mint, white), (1.52, 1.25, white, pink), (0.88, 1.05, pink, white)):
        y0 = 3.2
        cyl(0, y0, z - (0.4 if z < 0 else 0), r, h + (0.4 if z < 0 else 0), sponge, r * 0.985, n=64)
        cyl(0, y0, z + h * 0.42, r * 1.004, h * 0.13, choc if ice is not mint else pink, n=64)
        cyl(0, y0, z + h - 0.10, r * 1.06, 0.26, ice, r * 1.0, n=64, bevel=0.09)
        n = int(13 * r / 1.5)
        for k in range(n * 2):
            a = TAU * k / (n * 2) + 0.1
            l = (0.22 + 0.42 * rng.random()) * (1.0 if k % 2 else 0.5)
            px, py = r * 1.03 * math.cos(a), y0 + r * 1.03 * math.sin(a)
            if py > y0 + r * 0.6:
                continue
            w = TAU * r / (n * 2) * 0.62
            between((px, py, z + h), (px, py, z + h - l), w, ice)
            ball(px, py, z + h - l, w, ice)
        for k in range(int(r * 11)):
            a = TAU * k / int(r * 11)
            ball(r * 1.02 * math.cos(a), y0 + r * 1.02 * math.sin(a), z + h + 0.16, 0.15, trim)
        z += h
    for k in range(5):
        a = TAU * k / 5 + 0.3
        x, y = 0.55 * math.cos(a), 3.2 + 0.55 * math.sin(a)
        cyl(x, y, z + 0.1, 0.075, 0.75, striped("#ffffff", "#4aa0f0", 5, axis="Z") if k % 2 else striped("#ffffff", "#ffb020", 5, axis="Z"))
        ball(x, y, z + 1.0, 0.105, mat("#ffc030", emit=5), (1, 1, 1.7))
    ball(0, 3.2, z + 0.36, 0.34, straw)
    # ice-cream peaks behind
    for x, y, s, m in ((-5.0, 9, 1.75, mint), (5.3, 9, 2.0, mat("#ffe08a", 0.4)), (-7.6, 11, 1.9, pink), (8.0, 11, 1.7, white)):
        for i, (r, dz) in enumerate(((1.35, 0.6), (1.08, 1.55), (0.75, 2.3), (0.36, 2.9))):
            ball(x, y, dz * s * 0.8, r * s * 0.85, m, (1, 1, 0.75))
    # the garden of sweets in front
    def lolly(x, y, h, r, a, b):
        between((x, y, -0.4), (x, y, h), 0.075, white)
        cyl(x, y, h + r * 0.8, r, 0.24, striped(a, b, 7, "angle"), rot=(90, 0, 12), bevel=0.08)
    lolly(-2.45, -2.6, 1.55, 0.80, "#ff3c5a", "#fff4f4")
    lolly(-3.45, -0.2, 2.6, 0.62, "#ffb01a", "#fff4d8")
    lolly(3.15, -1.0, 2.3, 0.72, "#7a4cf0", "#f4ecff")
    cane = striped("#e8182c", "#ffffff", 2.4, axis="Z")
    for x, y, s, f in ((1.75, -3.6, 0.95, 1), (3.0, -3.0, 0.7, -1)):
        pts = [(x, y, -0.4), (x, y, 0.5 * s), (x, y, 1.45 * s)] + [(x + f * (0.42 - 0.42 * math.cos(math.pi * i / 5)) * s, y, (1.6 + 0.42 * math.sin(math.pi * i / 5)) * s) for i in range(6)] + [(x + f * 0.84 * s, y, 1.35 * s)]
        curve(pts, 0.13 * s, cane)
    cookie = mottled("#d08a3c", "#e8aa58", 5)
    for x, y, r in ((-1.75, -5.0, 0.62), (0.9, -5.4, 0.5)):
        cyl(x, y, -0.25, r, 0.26, cookie, bevel=0.08)
        for k in range(6):
            a, q = TAU * k / 6 + x, r * (0.6 if k % 2 else 0.3)
            ball(x + q * math.cos(a), y + q * math.sin(a), 0.03, 0.085, choc)
    for x, y, m in ((-0.4, -4.1, mat("#36c04a", 0.25)), (0.25, -3.6, straw), (-2.6, -4.0, mat("#ffb01a", 0.25)), (3.4, -4.4, mat("#3a9af0", 0.25)), (1.6, -2.7, mat("#ffb01a", 0.25))):
        ball(x, y, 0.08, 0.36, m, (1, 1, 1.05))
    lamp("SUN", (-6, -7, 9), 2.6, "#fff4e4", 0.1, (0, 2, 1))
    lamp("SUN", (6, -2, 5), 0.5, "#ffb0d8", 0.2, (0, 2, 1))
    return dict(frame="#e8568e", sat=1.18, contrast=1.10, gain=0.97)


def orrery():
    """Brass arms carry toy planets round a glowing sun."""
    begin("#2a3680", 0.35, eye=(0, -13, 2.4), look=(0.05, 0, 1.25), lens=50)
    sky = tg.sky_gradient("#050a2c", "#101a58", "#251a66", "#0a1040", w=300, h=300)
    neb = np.clip((tg.fbm(300, 300, 3, 5, 21) - 0.45) * 3, 0, 1)
    sky = tg.mix(sky, tg.solid(300, 300, "#9a3cc0"), neb * 0.55)
    neb2 = np.clip((tg.fbm(300, 300, 3, 5, 33) - 0.52) * 3.2, 0, 1)
    sky = tg.mix(sky, tg.solid(300, 300, "#2a8ae0"), neb2 * 0.55)
    rng = np.random.default_rng(5)
    for _ in range(90):
        sky = tg.draw(sky, tg.mask_circle(300, 300, 0.22 + 0.56 * rng.random(), 0.22 + 0.56 * rng.random(), 0.0028 + 0.003 * rng.random()), "#e8f0ff")
    for sx, sy, r in ((0.31, 0.33, 0.022), (0.66, 0.29, 0.018), (0.70, 0.58, 0.014)):
        sky = tg.draw(sky, tg.mask_poly(300, 300, tg.star_points(sx, sy, r, 0.22, 4)), "#ffffff")
    backdrop(sky, 40, -4, 62)
    brass, dark = mat("#e8aa3c", 0.24, 0.85), mat("#8a5a1c", 0.4, 0.7)
    ball(-0.15, 0, 1.25, 1.28, mat("#ff9a14", 0.5, emit=0.85))
    ball(-0.32, -0.42, 1.42, 1.0, mat("#ffd040", 0.5, emit=1.0))
    ball(-0.48, -0.86, 1.60, 0.62, mat("#fff0a0", 0.5, emit=1.0))
    for k in range(14):  # rays of the brass sun
        a = TAU * k / 14
        l = 2.2 if k % 2 else 1.85
        cx, cz = -0.15 + 1.5 * math.cos(a), 1.25 + 1.5 * math.sin(a)
        ob = cyl(cx, 0.1, cz, 0.23, (l - 1.2), brass, 0.0, rot=(0, 90 - math.degrees(a), 0), n=4)
    tilt = 17
    def orbit(r, t, m=brass):
        ring(-0.15, 0, 1.25, r, t, m, (tilt, -9, 0))
    orbit(3.0, 0.085)
    orbit(4.55, 0.13)
    def at(r, deg):
        a, t, s = math.radians(deg), math.radians(tilt), math.radians(-9)
        x, y, z = r * math.cos(a), r * math.sin(a), 0.0
        y, z = y * math.cos(t) - z * math.sin(t), y * math.sin(t) + z * math.cos(t)
        x, z = x * math.cos(s) + z * math.sin(s), -x * math.sin(s) + z * math.cos(s)
        return Vector((x - 0.15, y, z + 1.25))
    # teeth on the outer ring
    for k in range(56):
        p, q = at(4.55, k * 360 / 56), at(4.82, k * 360 / 56)
        between(p, q, 0.12, brass)
    p = at(4.55, 236)
    ball(p.x, p.y, p.z + 0.1, 1.12, mottled("#2f9a4a", "#58c8f0", 1.6, 0.4, 0.47, 0.53))
    p = at(4.55, 322)
    ball(p.x, p.y, p.z, 0.86, striped("#e8743c", "#ffd49a", 2.6, axis="Z", rough=0.45), rot=(18, 20, 0))
    for r, m in ((1.28, "#ffe6a8"), (1.5, "#c88ae0")):
        ring(p.x, p.y, p.z, r, 0.085, mat(m, 0.4, emit=0.15), (24, 20, 0)).scale = (1, 1, 0.35)
    p = at(3.0, 62)
    ball(p.x, p.y, p.z, 0.5, mat("#e4443a", 0.4))
    p = at(3.0, 158)
    ball(p.x, p.y, p.z, 0.44, mottled("#d8d8e4", "#8a8aa0", 4))
    p = at(4.55, 118)
    ball(p.x, p.y, p.z, 0.62, mat("#8ae0ff", 0.25))
    # comet
    head = Vector((2.75, 2.5, 4.65))
    ball(*head, 0.24, mat("#ffffff", emit=6))
    for k in range(26):
        t = k / 25
        ball(head.x + t * 2.2, head.y + 0.2, head.z + t * 0.95 + 0.06 * math.sin(t * 9), 0.22 * (1 - t) + 0.02, mat("#8fd4ff", emit=2.6 * (1 - t) + 0.2))
    lamp("POINT", (-0.15, -2.4, 1.4), 420, "#ffcf80", 1.0)
    lamp("AREA", (-5, -9, 8), 1300, "#fff0d8", 3, (0, 0, 1))
    lamp("AREA", (7, -2, 0), 350, "#5a8aff", 4, (0, 0, 1))
    return dict(frame="#3a5fd0", sat=1.15, contrast=1.10, gain=1.08)


def carnival():
    """The giant wheel and the big top at midnight; somebody is grinning in the moon."""
    begin("#4a3a8a", 0.7, eye=(0, -13, 1.7), look=(-0.15, 0, 2.95), lens=53)
    sky = tg.sky_gradient("#0c0a34", "#241a66", "#4a2a8a", "#7a3a90", w=300, h=300)
    x, y = tg.grid(300, 300)
    d = np.hypot(x - 0.665, y - 0.345)
    sky = tg.mix(sky, tg.solid(300, 300, "#8a86d8"), np.clip(1 - d / 0.24, 0, 1) ** 1.4 * 0.8)
    sky = tg.draw(sky, tg.mask_circle(300, 300, 0.665, 0.345, 0.095), "#fdf3c4")
    for cx, cy, r in ((0.635, 0.315, 0.017), (0.70, 0.372, 0.021), (0.672, 0.298, 0.010), (0.645, 0.385, 0.012)):
        sky = tg.draw(sky, tg.mask_circle(300, 300, cx, cy, r), "#e2d298")
    rng = np.random.default_rng(3)
    for _ in range(45):
        sky = tg.draw(sky, tg.mask_circle(300, 300, 0.2 + 0.6 * rng.random(), 0.2 + 0.36 * rng.random(), 0.002 + 0.002 * rng.random()), "#dfe4ff")
    mist = np.clip((tg.noise(300, 300, 3, 8, cells_y=12) * 0.6 + tg.fbm(300, 300, 3, 4, 2) * 0.6 - 0.62) * 4, 0, 1)
    sky = tg.mix(sky, tg.solid(300, 300, "#6a4aa8"), mist * 0.55)
    backdrop(sky, 40, 4, 62)
    cube(0, 0, -0.2, 60, 60, 0.2, mottled("#3c3468", "#565090", 2.4, 0.35), 0)
    steel, bulb = mat("#b0a0f0", 0.45, 0.0, emit=0.12), [mat(c, emit=e) for c, e in (("#ffd86a", 7), ("#ff6a4a", 6), ("#7ae0ff", 5))]
    # the wheel
    wx, wy, wz, R = -1.35, 5.0, 4.25, 3.35
    for dy in (-0.35, 0.35):
        ring(wx, wy + dy, wz, R, 0.13, steel, (90, 0, 0))
        ring(wx, wy + dy, wz, R * 0.62, 0.08, steel, (90, 0, 0))
        for k in range(8):
            a = TAU * (k + 0.5) / 8
            between((wx, wy + dy, wz), (wx + R * math.cos(a), wy + dy, wz + R * math.sin(a)), 0.08, steel)
        for s in (-1, 1):
            between((wx, wy + dy * 1.6, wz), (wx + s * 2.1, wy + dy * 2.4, 0), 0.12, mat("#c23a5a", 0.5))
    ball(wx, wy - 0.4, wz, 0.42, bulb[0], (1, 0.6, 1))
    for k in range(24):
        a = TAU * k / 24
        ball(wx + R * math.cos(a), wy - 0.45, wz + R * math.sin(a), 0.15, bulb[k % 2])
    cols = ["#e8384a", "#ffb82a", "#38b0e8", "#58c850"]
    for k in range(8):
        a = TAU * (k + 0.5) / 8
        gx, gz = wx + R * math.cos(a), wz + R * math.sin(a) - 0.42
        ball(gx, wy - 0.3, gz, 0.52, mat(cols[k % 4], 0.4, emit=0.35), (1, 1, 0.75))
        cyl(gx, wy - 0.3, gz + 0.36, 0.6, 0.34, mat("#fff0d0", 0.5, emit=0.3), 0.05)
    # the big top
    tx, ty = 2.75, 1.6
    canvas = striped("#e8242e", "#fff4dc", 8, "angle", rough=0.7)
    cyl(tx, ty, 0, 2.15, 1.35, canvas, 2.15, n=54)
    cyl(tx, ty, 1.35, 2.42, 1.35, canvas, 0.75, n=54)
    cyl(tx, ty, 2.70, 0.78, 0.85, canvas, 0.0, n=54)
    between((tx, ty, 3.4), (tx, ty, 4.25), 0.04, steel)
    cube(tx + 0.36, ty, 4.05, 0.7, 0.04, 0.34, mat("#ffc21a", 0.5, emit=0.6), 0)
    for k in range(40):
        a = TAU * k / 40
        ball(tx + 2.44 * math.cos(a), ty + 2.44 * math.sin(a), 1.33, 0.085, bulb[0])
    cyl(tx - 0.55, ty - 2.05, 0, 0.62, 1.2, mat("#ffcf60", emit=1.6), 0.02, n=4)
    # a friendly face among the stalls
    ghost = mat("#f6f4ff", 0.6, emit=0.35)
    gx, gy, gz = -2.15, -2.6, 1.2
    ball(gx, gy, gz, 0.98, ghost)
    cyl(gx + 0.55, gy + 0.55, gz - 0.55, 0.35, 0.9, ghost, 0.0, rot=(-40, 120, 0))
    for s in (-1, 1):
        ball(gx + 0.13 + s * 0.27, gy - math.sqrt(0.91 - (0.13 + s * 0.27) ** 2), gz + 0.22, 0.17, mat("#181020", 0.3), (0.75, 0.5, 1.35))
        ball(gx + s * 0.98, gy - 0.25, gz - 0.05, 0.27, ghost, (1, 0.7, 0.8))
    ball(gx + 0.13, gy - 0.80, gz - 0.33, 0.34, mat("#a81c38", 0.4), (1, 0.42, 0.55))
    # bulbs on a string from the left to the tent
    for i in range(15):
        t = i / 14
        x0, z0 = -5 + t * 7.8, 3.1 - 1.2 * math.sin(math.pi * t) + 0.75 * t
        ball(x0, -0.6, z0, 0.12, bulb[i % 3])
        if i:
            between(prev, (x0, -0.6, z0 + 0.08), 0.022, steel)
        prev = (x0, -0.6, z0 + 0.08)
    for x0, y0 in ((-0.2, -0.6), (0.75, -4.4)):
        between((x0, y0, 0), (x0, y0, 1.35), 0.06, steel)
        ball(x0, y0, 1.5, 0.21, bulb[0])
        lamp("POINT", (x0, y0 - 0.2, 1.4), 90, "#ffc060", 0.2)
    lamp("SUN", (5, 6, 8), 0.8, "#9a9aff", 0.05, (0, 0, 1))
    lamp("AREA", (-3, -9, 7), 1500, "#c4b8ff", 4, (0, 1, 2))
    lamp("AREA", (5, -7, 2), 700, "#ffb060", 2, (2.7, 1.6, 1.5))
    return dict(frame="#7a3cc0", sat=1.12, contrast=1.10, gain=1.08)


def hero():
    """Mario, painted for the empty frame in the gallery, which is 300 wide and 380 high."""
    begin("#7a6a5a", 0.75, eye=(1.6, -14, 3.0), look=(0.16, 0, 2.72), lens=88)
    bpy.context.scene.render.pixel_aspect_y = 380 / 300
    x, y = tg.grid(256, 256)
    d = np.hypot(x - 0.42, y - 0.42)
    wall = tg.ramp(np.clip(d * 1.9, 0, 1), (0, "#7f9a5a"), (0.45, "#4c6a48"), (1, "#1c2c2e"))
    wall = tg.shade(wall, 0.85 + 0.3 * tg.fbm(256, 256, 7, 4, 3))
    backdrop(wall, 6, 3, 14)
    red, blue, skin = mat("#e0201c", 0.45), mat("#2448d8", 0.5), mat("#ffb888", 0.5)
    hair, black, white, gold = mat("#4a2410", 0.6), mat("#1c1014", 0.4), mat("#fbfaf4", 0.4), mat("#ffc41c", 0.3, emit=0.15)
    # shoulders, overalls
    ball(0, 0.35, 0.55, 1.5, red, (1.18, 0.72, 1.0))
    for s in (-1, 1):
        ball(1.55 * s, 0.35, 0.35, 0.72, red, (0.9, 0.9, 1.3))
        between((0.98 * s, -0.40, 1.55), (0.66 * s, -0.95, 0.2), 0.24, blue)
        ball(0.70 * s, -1.02, 0.50, 0.24, gold, (1, 0.5, 1))
    ball(0, 0.0, -0.55, 1.35, blue, (1.12, 0.85, 1.0))
    # head
    ball(0, 0, 3.0, 1.18, skin, (1.0, 0.95, 1.0))
    ball(0, -0.10, 2.52, 0.98, skin, (1.0, 0.95, 0.78))
    for s in (-1, 1):
        ball(1.17 * s, 0.10, 2.95, 0.34, skin, (0.5, 0.8, 1.05))
        ball(1.02 * s, 0.05, 2.62, 0.36, hair, (0.55, 0.9, 1.25))
        ball(0.33 * s, -0.98, 3.20, 0.30, white, (0.78, 0.42, 1.25))
        ball(0.27 * s, -1.10, 3.17, 0.175, mat("#2f8ae8", 0.3), (0.85, 0.35, 1.25))
        ball(0.25 * s, -1.165, 3.17, 0.10, black, (0.85, 0.35, 1.3))
        ball(0.23 * s, -1.21, 3.26, 0.04, white)
        curve([(0.16 * s, -1.10, 3.62), (0.38 * s, -1.08, 3.78), (0.64 * s, -0.92, 3.60)], 0.085, black)
        for k, (px, pz, r) in enumerate(((0.20, 2.45, 0.27), (0.48, 2.42, 0.26), (0.74, 2.50, 0.21))):  # moustache
            ball(px * s, -1.12 + 0.11 * k, pz, r, black, (1.05, 0.55, 0.82))
    ball(0, -1.30, 2.86, 0.43, mat("#ffa878", 0.38), (1.08, 0.95, 0.94))
    curve([(-0.50, -0.86, 2.22), (-0.28, -1.02, 1.98), (0, -1.06, 1.90), (0.28, -1.02, 1.98), (0.50, -0.86, 2.22)], 0.10, mat("#9c1a22", 0.4))
    # cap
    ball(0, 0.16, 4.02, 1.32, red, (1.03, 0.98, 0.68), (-12, 0, 0))
    ball(0, -0.66, 3.90, 0.98, red, (1.08, 0.90, 0.16), (4, 0, 0))
    cyl(0, -1.05, 4.36, 0.44, 0.10, white, rot=(66, 0, 0), bevel=0.03)
    text("M", 0, -1.13, 4.38, 0.74, red, (66, 0, 0), 0.04)
    # what he found
    star = [(0.56 * math.cos(TAU * k / 10 + math.pi / 2) * (1 if k % 2 == 0 else 0.46), 0.56 * math.sin(TAU * k / 10 + math.pi / 2) * (1 if k % 2 == 0 else 0.46)) for k in range(10)]
    me = bpy.data.meshes.new("star")
    sx, sy, sz = 1.62, -1.3, 1.72
    vs = [(sx + a, sy, sz + b) for a, b in star] + [(sx, sy - 0.22, sz), (sx, sy + 0.22, sz)]
    me.from_pydata(vs, [], [(k, (k + 1) % 10, 10) for k in range(10)] + [((k + 1) % 10, k, 11) for k in range(10)])
    ob = bpy.data.objects.new("star", me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(mat("#ffd21c", 0.3, emit=0.55))
    for s in (-1, 1):
        ball(sx + 0.10 * s, sy - 0.20, sz + 0.02, 0.05, black, (0.8, 0.5, 1.7))
    ball(1.72, -0.75, 1.10, 0.42, white, (1.1, 0.8, 0.85))
    lamp("AREA", (-5, -8, 8), 1050, "#ffe2b8", 2.5, (0, 0, 3))
    lamp("AREA", (6, -4, 3), 260, "#8fb0ff", 3, (0, 0, 2.6))
    lamp("AREA", (2, 5, 8), 500, "#ffd090", 3, (0, 0, 3.6))
    return dict(frame=None, sat=1.10, contrast=1.10, gain=1.03)


SCENES = [("tbt", toybox), ("wmh", windmill), ("sss", summit), ("slo", orrery), ("mnc", carnival), ("hero", hero)]


# -- from the render to the picture -----------------------------------------------------------------------------------
def moulding(color):
    """64 x 64 with a frame of 5 texels, lit from the top left like the original ones."""
    img = np.zeros((64, 64, 3), np.float32)
    base = tg.rgb(color)
    ring_ = [0.16, 0.62, 1.30, 0.86, 0.30]  # from the outside inwards
    ring2 = [0.12, 0.42, 0.80, 1.18, 0.38]  # lower right
    for y in range(64):
        for x in range(64):
            d = min(x, y, 63 - x, 63 - y)
            if d < 5:
                tl = (x == d and y >= x and 63 - y >= x) or (y == d and x >= y and 63 - x >= y)
                k = (ring_ if tl else ring2)[d]
                c = base * k
                img[y, x] = np.clip(c + max(0, k - 1) * 0.75, 0, 1)
    return img


def finish(big, frame, sat=1.1, contrast=1.05, gain=1.0):
    """big: the render, SIZE x SIZE. 54 x 54 with a little extra bite, inside a painted moulding; 64 x 64 without one."""
    n = 54 if frame else 64
    k = SIZE // n
    cut = (SIZE - n * k) // 2
    small = (big[cut:cut + n * k, cut:cut + n * k].reshape(n, k, n, k, 3) ** 2.2).mean((1, 3)) ** (1 / 2.2)
    soft = (small + np.roll(small, 1, 0) + np.roll(small, -1, 0) + np.roll(small, 1, 1) + np.roll(small, -1, 1)) / 5
    small[1:-1, 1:-1] += (small - soft)[1:-1, 1:-1] * 0.55
    grey = small.mean(2, keepdims=True)
    small = (grey + (small - grey) * sat - 0.5) * contrast + 0.5
    if not frame:
        return np.clip(small * gain, 0, 1)
    img = moulding(frame)
    img[5:59, 5:59] = np.clip(small * gain, 0, 1)
    return img


def c_bytes(img):
    v = np.clip(np.round(img * 31), 0, 31).astype(int)
    w = (v[..., 0] << 11 | v[..., 1] << 6 | v[..., 2] << 1 | 1).ravel()
    vals = [b for p in w for b in (p >> 8, p & 255)]
    return "\n".join("    " + " ".join(f"0x{b:02X}," for b in vals[i:i + 32]) for i in range(0, len(vals), 32))


def main():
    out = ["// Painted by expansion/levels/castle/paintings.py: 64 x 64, RGBA16, each in two halves.\n"]
    cache = PREVIEW or pathlib.Path(bpy.app.tempdir)
    cache.mkdir(parents=True, exist_ok=True)
    only, sheet = ARGS[1:], []
    for i, (name, scene) in enumerate(SCENES):
        raw = cache / f"render_{name}.png"
        settings = cache / f"render_{name}.json"
        import json
        if only and name not in only and raw.exists():
            big, look = tg.read_png(str(raw))[..., :3], json.loads(settings.read_text())
        else:
            look = scene()
            big = render(raw)
            settings.write_text(json.dumps(look))
        img = finish(big, **look)
        sheet.append(img)
        for half, part in (("bottom", img[32:]), ("top", img[:32])):
            out.append(f"ALIGNED8 static const Texture wing_picture_{i}_{half}[] = {{ // {name}\n{c_bytes(part)}\n}};\n")
    OUT.write_text("\n".join(out))
    if PREVIEW:
        tg.write_png(str(PREVIEW / "pictures.png"), np.concatenate([np.pad(s, ((2, 2), (2, 2), (0, 0)), constant_values=0.4) for s in sheet], 1), 6)


main()
