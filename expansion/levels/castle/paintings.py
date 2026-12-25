"""Paints the five pictures of the new courses and the one in the gallery that appears at the end: blender -b --python expansion/levels/castle/paintings.py [-- folder for previews] [names]

The paintings of the original are little rendered scenes with a painted moulding, 64 x 64. These are made the same way: a scene per
course, rendered large, scaled down to 54 x 53, sharpened, framed and written to levels/castle_inside/wing_pictures.inc.c as two halves of
64 x 32 that share the row in the middle. What they show is what one finds in there: look at the course before changing one.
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
def stones(colors, joint, scale=2.0, gap=0.07, rough=0.85):
    """Walling: cells of different colours with dark joints."""
    m = mat(colors[0], rough)
    t = m.node_tree
    geo = t.nodes.new("ShaderNodeTexCoord")
    cell, edge = t.nodes.new("ShaderNodeTexVoronoi"), t.nodes.new("ShaderNodeTexVoronoi")
    edge.feature = "DISTANCE_TO_EDGE"
    r, cmp_, mixn = t.nodes.new("ShaderNodeValToRGB"), t.nodes.new("ShaderNodeMath"), t.nodes.new("ShaderNodeMix")
    mapping = t.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (1, 1, 1.7)
    t.links.new(geo.outputs["Object"], mapping.inputs[0])
    for n in (cell, edge):
        n.inputs["Scale"].default_value = scale
        t.links.new(mapping.outputs[0], n.inputs["Vector"])
    r.color_ramp.interpolation = "CONSTANT"
    while len(r.color_ramp.elements) < len(colors):
        r.color_ramp.elements.new(0.5)
    for i, c in enumerate(colors):
        r.color_ramp.elements[i].position, r.color_ramp.elements[i].color = i / len(colors), lin(c)
    t.links.new(cell.outputs["Color"], r.inputs[0])
    cmp_.operation, cmp_.inputs[1].default_value = "LESS_THAN", gap
    t.links.new(edge.outputs["Distance"], cmp_.inputs[0])
    mixn.data_type = "RGBA"
    t.links.new(cmp_.outputs[0], mixn.inputs["Factor"])
    t.links.new(r.outputs[0], mixn.inputs[6])
    mixn.inputs[7].default_value = lin(joint)
    t.links.new(mixn.outputs[2], t.nodes["Principled BSDF"].inputs["Base Color"])
    return m


def gable(x, y, z, w, d, h, m, over=0.0):
    """A roof with its gable to the front."""
    a, b = w / 2 + over, d / 2 + over
    me = bpy.data.meshes.new("g")
    me.from_pydata([(x - a, y - b, z), (x + a, y - b, z), (x, y - b, z + h), (x - a, y + b, z), (x + a, y + b, z), (x, y + b, z + h)], [], [(0, 1, 2), (4, 3, 5), (1, 4, 5, 2), (3, 0, 2, 5), (0, 3, 4, 1)])
    ob = bpy.data.objects.new("g", me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(m)
    return ob


def star5(x, y, z, r, m, inner=0.46, d=0.12, rot=0.0):
    """A thick star that faces the viewer."""
    pts = [(r * (1 if k % 2 == 0 else inner) * math.cos(TAU * k / 10 + math.pi / 2 + rot), r * (1 if k % 2 == 0 else inner) * math.sin(TAU * k / 10 + math.pi / 2 + rot)) for k in range(10)]
    me = bpy.data.meshes.new("star")
    me.from_pydata([(x + a, y, z + b) for a, b in pts] + [(x, y - d, z), (x, y + d, z)], [], [(k, (k + 1) % 10, 10) for k in range(10)] + [((k + 1) % 10, k, 11) for k in range(10)])
    ob = bpy.data.objects.new("star", me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(m)
    return ob


def toybox():
    """The block castle on its green rug by night: red and blue roofs, the window with its curtains, the train in front."""
    begin("#7a80c0", 0.55, eye=(1.7, -13.5, 5.6), look=(0.0, 0.6, 2.95), lens=50)
    paper = tg.sky_gradient("#141f52", "#1c2c6c", "#28408c", "#3a559c", w=256, h=256)
    for i in range(9):
        cx = 0.18 + i * 0.085
        paper = tg.draw(paper, tg.mask_circle(256, 256, cx, 0.60 + 0.012 * (i % 2), 0.052), "#8a96cc")
    for x, y, r in ((0.46, 0.30, 0.016), (0.55, 0.24, 0.020), (0.66, 0.33, 0.024), (0.72, 0.24, 0.014), (0.60, 0.41, 0.014), (0.70, 0.45, 0.016), (0.34, 0.24, 0.014), (0.41, 0.44, 0.012)):
        paper = tg.draw(paper, tg.mask_poly(256, 256, tg.star_points(x, y, r, 0.45)), "#ffe88a")
    backdrop(paper, 11, 4, 30)
    floor = striped("#a06838", "#86522c", 0.42, axis="X", rough=0.5)
    cube(0, 0, -0.2, 44, 21, 0.2, floor, 0)
    red, blue, yellow, green = mat("#e42a1c", 0.35), mat("#2458d8", 0.35), mat("#ffc21a", 0.3), mat("#2c9a3c", 0.5)
    cream, wood, dark, grey = mat("#f6e4bc", 0.5), mat("#d8a868", 0.5), mat("#33303a", 0.35), mat("#dcd6cc", 0.6)
    orange, purple = mat("#f07a18", 0.4), mat("#7a3cc0", 0.4)
    cyl(0, 1.6, -0.1, 6.6, 0.14, mat("#efe4c4", 0.9), n=80)
    cyl(0, 1.6, -0.1, 5.9, 0.20, mat("#2f8f3a", 0.9), n=80)
    # window, moonlit, with red curtains
    wx, wy, wz = -3.4, 10.4, 6.4
    cube(wx, wy, wz, 3.6, 0.2, 5.0, mat("#5a88d8", 0.5, emit=0.75), 0)
    for dx in (-1.8, 0, 1.8):
        cube(wx + dx, wy - 0.15, wz, 0.22, 0.2, 5.2, grey, 0.03)
    for dz in (-2.5, 0.2, 2.5):
        cube(wx, wy - 0.15, wz + dz, 3.8, 0.2, 0.22, grey, 0.03)
    for sx in (-1, 1):
        for k in range(4):
            cyl(wx + sx * (2.05 + 0.32 * k), wy - 0.4, 3.0, 0.24, 6.8, mat("#b8202c" if k % 2 else "#d8303a", 0.7), 0.2)

    def block(x, y, z, s, colour, letter, turn=0):
        cube(x, y, z + s / 2, s, s, s, wood, s * 0.07, (0, 0, turn))
        for k in (0, 90):  # front and right-hand face
            a = math.radians(turn + k)
            nx, ny = math.sin(a), -math.cos(a)
            cx, cy = x + nx * s * 0.5, y + ny * s * 0.5
            cube(cx, cy, z + s / 2, s * 0.84, 0.04, s * 0.84, colour, 0.02, (0, 0, turn + k))
            cube(cx + nx * 0.02, cy + ny * 0.02, z + s / 2, s * 0.68, 0.05, s * 0.68, cream, 0.02, (0, 0, turn + k))
            text(letter, cx + nx * 0.05, cy + ny * 0.05, z + s / 2 - 0.02, s * 0.84, colour, (90, 0, turn + k), 0.05)

    def tower(x, y, z, r, h, roof):
        cyl(x, y, z, r, h, grey, r * 0.94)
        cyl(x, y, z + h - 0.12, r * 1.22, 0.2, yellow, bevel=0.04)
        cyl(x, y, z + h + 0.06, r * 1.32, r * 2.1, roof, 0.0)
        ball(x, y, z + h + 0.06 + r * 2.1, 0.12, yellow)

    s = 1.62
    block(-2.95, 0.2, 0, s, red, "T", -3)
    block(2.95, 0.2, 0, s, green, "Y", 4)
    tower(-2.95, 0.3, s, 0.62, 1.05, red)
    tower(2.95, 0.3, s, 0.62, 1.05, blue)
    # gatehouse
    cube(0, 0.1, 1.05, 3.1, 1.9, 2.1, blue, 0.05)
    cube(0, -0.88, 0.55, 1.15, 0.1, 1.1, mat("#14381c", 0.9), 0)
    cyl(0, -0.88, 1.1, 0.575, 0.1, mat("#14381c", 0.9), rot=(90, 0, 0))
    gable(0, 0.1, 2.1, 3.1, 1.9, 1.15, red, 0.28)
    star5(0, -1.25, 2.55, 0.34, yellow)
    # the keep
    block(-0.9, 3.6, 1.2, s, purple, "S", 5)
    block(0.8, 3.6, 1.2, s, green, "M", -4)
    block(-0.05, 3.6, 1.2 + s, s, orange, "9", 3)
    for dx in (-0.55, 0.55):
        for dy in (-0.5, 0.5):
            cyl(-0.05 + dx, 3.6 + dy, 1.2 + 2 * s, 0.12, 0.85, grey)
    cyl(-0.05, 3.6, 2.05 + 2 * s, 1.12, 1.55, red, 0.0, n=4, rot=(0, 0, 0)).rotation_euler[2] = math.radians(45)
    between((-0.05, 3.6, 3.5 + 2 * s), (-0.05, 3.6, 4.35 + 2 * s), 0.05, dark)
    cube(0.36, 3.6, 4.12 + 2 * s, 0.8, 0.05, 0.44, yellow, 0)
    # track and train, along the edge of the rug
    e, k_ = -5.0, 0.92
    for i in range(18):
        cube(-6.4 + i * 0.75, e, 0.04, 0.26, 1.6, 0.12, wood, 0.03)
    for off in (-0.5, 0.5):
        cube(0, e + off, 0.15, 14, 0.09, 0.12, orange, 0)
    def at(x, z):
        return (0.55 + x * k_, e, 0.12 + z * k_)
    x0, _, z0 = at(-0.2, 0.62); cube(x0, e, z0, 3.0 * k_, 1.1, 0.32, red, 0.08)
    x0, _, z0 = at(0.35, 1.28); cyl(x0, e, z0, 0.55, 1.9, blue, rot=(0, 90, 0), bevel=0.06)
    for dx in (1.33, 0.25):
        x0, _, z0 = at(dx, 1.28); ring(x0, e, z0, 0.51, 0.08, yellow, (0, 90, 0))
    x0, _, z0 = at(1.38, 1.28); ball(x0, e, z0, 0.42, dark, (0.35, 1, 1))
    x0, _, z0 = at(0.85, 1.72); cyl(x0, e, z0, 0.18, 0.55, yellow, 0.34, bevel=0.03)
    x0, _, z0 = at(-1.15, 1.42); cube(x0, e, z0, 0.95, 1.1, 1.3, red, 0.08)
    x0, _, z0 = at(-1.15, 2.2); cube(x0, e, z0, 1.3, 1.4, 0.2, green, 0.07)
    x0, _, z0 = at(-1.15, 1.62); cube(x0, e - 0.55, z0, 0.55, 0.05, 0.5, mat("#ffe9a0", 0.4, emit=1.6), 0.03)
    for dx, r in ((-1.15, 0.50), (0.05, 0.36), (0.95, 0.36)):
        x0, _, z0 = at(dx, r); cyl(x0, e - 0.6, z0 + 0.06, r, 0.2, yellow, rot=(90, 0, 0), bevel=0.04)
        cyl(x0, e - 0.68, z0 + 0.06, r * 0.42, 0.2, red, rot=(90, 0, 0), bevel=0.03)
    x0, _, z0 = at(-3.3, 0.8); cube(x0, e, z0, 1.8, 1.1, 0.75, green, 0.08)
    for dx in (-3.85, -2.75):
        x0, _, z0 = at(dx, 0.34); cyl(x0, e - 0.55, z0 + 0.06, 0.34, 0.2, yellow, rot=(90, 0, 0), bevel=0.04)
    for dx, dz, m in ((-3.8, 1.35, red), (-3.2, 1.42, yellow), (-2.8, 1.3, blue)):
        x0, _, z0 = at(dx, dz); ball(x0, e, z0, 0.35, m)
    lamp("AREA", (6, -10, 11), 2300, "#ffdcb0", 3, (0, 0, 2))
    lamp("AREA", (-8, 2, 9), 900, "#a8c0ff", 3, (0, 2, 2))
    lamp("AREA", (0, 9, 10), 260, "#8aa8ff", 4, (0, 4, 2))
    return dict(frame="#d99a1c", sat=1.12, contrast=1.08, gain=1.06)


def windmill():
    """The mill on its terraces of blue-grey stone, round trees in every colour of autumn, a red barn."""
    begin("#d8a090", 0.62, eye=(0.3, -17, 2.2), look=(0.1, 0, 4.55), lens=54)
    sky = tg.sky_gradient("#d07a86", "#ea9480", "#f8b07c", "#ffd08c", "#ffe2a8", w=300, h=300)
    x, y = tg.grid(300, 300)
    streak = np.clip((tg.noise(300, 300, 3, 5, cells_y=14) * 0.55 + tg.fbm(300, 300, 3, 5, 12) * 0.6 - 0.60) * 4, 0, 1) * np.clip((0.62 - y) * 6, 0, 1)
    sky = tg.mix(sky, tg.solid(300, 300, "#ffc4a0"), streak * 0.6)
    for (cx, w_, h_, c) in ((0.30, 0.22, 0.085, "#c47a7c"), (0.72, 0.20, 0.10, "#b46e78"), (0.52, 0.24, 0.05, "#d0887c")):
        sky = np.where((y > 0.60 - h_ * np.exp(-((x - cx) / w_ * 1.7) ** 2))[..., None], tg.rgb(c), sky)
    backdrop(sky, 40, 5, 60)
    grass, path_m = mottled("#7a7a26", "#b09432", 1.3, lo=0.4, hi=0.62), mat("#c08a58", 0.9)
    base = lambda x, y: 0.10 * math.sin(x * 1.3) + 0.6 * math.exp(-(x * x + (y - 4) ** 2) / 30) - 0.05 * max(0, -y - 2)
    hill(base, -16, 16, -14, 20, grass)
    hill(lambda x, y: 1.0 * math.sin(x * 0.5 + 2.6) + 0.9, -18, 18, 13, 19, mottled("#d8762c", "#e8a03c", 1.6))
    for k in range(26):
        t = k / 25
        px, py = lerp_(1.3, 0.0, t) + 0.5 * math.sin(t * 5), lerp_(-9.5, 0.2, t)
        ball(px, py, base(px, py) - 0.10, 0.85 - 0.35 * t, path_m, (1, 1, 0.22))
    # terraces
    mx, my = 0.0, 4.2
    wall = stones(["#8a8698", "#746f88", "#9a94a0", "#6a6680"], "#3e3a4c", 1.5)
    moss = mottled("#6f8a2c", "#94a03a", 2.2)
    for r, z0, z1 in ((4.7, -0.3, 1.15), (3.55, 1.1, 2.15), (2.6, 2.1, 2.95)):
        cyl(mx, my, z0, r, z1 - z0, wall, r * 0.97, n=20)
        cyl(mx, my, z1 - 0.10, r * 1.015, 0.24, moss, r * 0.985, n=20, bevel=0.06)
    mz = 3.05
    plaster, wood, dark, roof = mat("#f0dfbe", 0.8), mat("#7a4424", 0.7), mat("#4a2818", 0.7), mottled("#9a3a28", "#b8503a", 5)
    cyl(mx, my, mz, 1.62, 0.95, stones(["#9a94a0", "#807a90", "#a8a2a8"], "#4a4456", 2.4), 1.5, n=8)
    cyl(mx, my, mz + 0.9, 1.72, 0.16, wood, n=8)
    cyl(mx, my, mz + 1.0, 1.40, 2.0, plaster, 1.02, n=8)
    for k in range(8):  # timber
        a, b = TAU * k / 8, TAU * (k + 1) / 8
        p = lambda t, r, z: (mx + r * math.cos(t), my + r * math.sin(t), mz + z)
        between(p(a, 1.42, 1.0), p(a, 1.05, 3.0), 0.09, wood)
        between(p(a, 1.24, 2.0), p(b, 1.24, 2.0), 0.07, wood)
    cyl(mx, my, mz + 2.95, 1.36, 0.16, wood, n=16)
    ball(mx, my, mz + 3.05, 1.18, roof, (1, 1, 0.95))
    for dx in (-0.42, 0.42):
        cube(mx + dx, my - 1.18, mz + 1.5, 0.34, 0.16, 0.5, mat("#ffe27a", 0.5, emit=2.2), 0.02, (-12, 0, 0))
    hub = Vector((mx, my - 1.75, mz + 2.75))
    cyl(hub.x, hub.y + 0.35, hub.z, 0.34, 0.9, mat("#e02a24", 0.4), rot=(90, 0, 0), bevel=0.05)
    cloth = mat("#fff0d8", 0.8, emit=0.12)
    for k in range(4):
        a = math.radians(33 + 90 * k)
        u, v = Vector((math.cos(a), 0, math.sin(a))), Vector((-math.sin(a), 0, math.cos(a)))
        between(hub, hub + u * 4.0, 0.12, dark)
        c = hub + u * 2.55 + v * 0.52 + Vector((0, 0.03, 0))
        cube(c.x, c.y, c.z, 2.75, 0.05, 0.96, cloth, 0, (0, -math.degrees(a), 0))
        for i in range(4):
            q = hub + u * (1.18 + i * 0.92)
            between(q, q + v * 1.02, 0.05, dark)
        between(hub + u * 1.18 + v * 1.02, hub + u * 3.94 + v * 1.02, 0.05, dark)
    # trees like cauliflowers
    rng = random.Random(4)
    tones = [mottled("#f08a1c", "#ffb03c", 4), mottled("#c8261c", "#ea4a26", 4), mottled("#f0b01e", "#ffd850", 4)]

    def tree(x, y, s, i, z=None):
        z = base(x, y) if z is None else z
        cyl(x, y, z - 0.1, 0.15 * s, 0.9 * s, dark, 0.11 * s)
        ball(x, y, z + 1.45 * s, 0.72 * s, tones[i])
        for k in range(16):
            t = math.acos(1 - 1.7 * (k + 0.5) / 16)
            a = k * 2.4
            ball(x + 0.62 * s * math.sin(t) * math.cos(a), y + 0.62 * s * math.sin(t) * math.sin(a), z + (1.45 + 0.60 * math.cos(t)) * s, 0.31 * s, tones[i])
    for x, y, s, i in ((-4.5, 0.6, 1.35, 1), (4.75, 1.4, 1.5, 0), (-5.4, 5.0, 1.4, 0), (5.6, 5.4, 1.5, 2), (-2.75, -3.4, 0.92, 2)):
        tree(x, y, s, i)
    for x, s, i, z in ((-2.95, 0.66, 2, 2.15), (3.05, 0.70, 1, 2.15), (-4.1, 0.66, 0, 1.15), (4.15, 0.62, 2, 1.15)):
        tree(x, 2.7 if z < 2 else 3.4, s, i, z)
    # barn
    bx, by = 3.1, -2.6
    red, bz = mat("#c4261e", 0.6), base(3.1, -2.6)
    cube(bx, by, bz + 0.62, 1.7, 1.5, 1.3, red, 0.02)
    gable(bx, by, bz + 1.25, 1.7, 1.5, 0.75, red)
    for s_ in (-1, 1):
        cube(bx + s_ * 0.52, by, bz + 1.66, 1.38, 1.95, 0.12, mat("#8a3430", 0.7), 0.02, (0, s_ * 41, 0))
        between((bx, by - 1.0, bz + 2.03), (bx + s_ * 1.0, by - 1.0, bz + 1.18), 0.07, cloth)
    cube(bx, by - 0.76, bz + 0.45, 0.62, 0.08, 0.95, dark, 0)
    # pumpkins
    for x, y, r in ((-2.9, -6.6, 0.78), (-1.75, -7.2, 0.48)):
        z = base(x, y)
        pm = mat("#f47a12", 0.4)
        for k in range(9):
            a = TAU * k / 9
            ball(x + 0.42 * r * math.cos(a), y + 0.42 * r * math.sin(a), z + r * 0.70, r * 0.62, pm, (1, 1, 1.18))
        curve([(x, y, z + r * 1.3), (x, y, z + r * 1.6), (x + 0.12, y, z + r * 1.85)], 0.075, mat("#5a7a22", 0.7))
    lamp("SUN", (7, -8, 7), 3.4, "#ffdcb0", 0.05, (0, 2, 3))
    lamp("SUN", (-7, 8, 6), 1.2, "#ff9a78", 0.05, (0, 2, 3))
    return dict(frame="#c86414", sat=1.10, contrast=1.07, gain=1.02)


def lerp_(a, b, t):
    return a + (b - a) * t


def summit():
    """The cake as high as a mountain, the giant doughnut and the gingerbread house on their lawn of mint icing."""
    begin("#ffe4ec", 0.62, eye=(0.2, -15, 3.6), look=(0.1, 0, 3.1), lens=54)
    sky = tg.sky_gradient("#7accf2", "#a4dcf6", "#d4ecf6", "#ffe8ea", "#ffd8dc", w=300, h=300)
    for cx, cy, k in ((0.31, 0.40, 1.0), (0.70, 0.36, 0.9)):
        for dx, dy, rr in ((-0.055, 0.010, 0.022), (-0.02, -0.010, 0.034), (0.024, -0.002, 0.028), (0.06, 0.012, 0.018)):
            sky = tg.draw(sky, tg.mask_circle(300, 300, cx + dx * k, cy + dy * k, rr * k), "#fffafa")
    backdrop(sky, 40, 7, 56)
    pink, white, mint, choc = mat("#ff78a4", 0.35), mat("#fff8f0", 0.35), mat("#48c8b0", 0.35), mat("#5a2a18", 0.3)
    dough, vanilla_, rose = mottled("#7a4024", "#5c2c18", 7), mottled("#f0be6c", "#dca04c", 7), mat("#ffb8c8", 0.5)
    straw, ginger = mat("#e8182c", 0.25), mottled("#b46a30", "#c88040", 5)
    lawn, biscuit = mottled("#5cc48c", "#7cd8a0", 1.5), mottled("#d8963c", "#eab460", 4)
    ground = lambda x, y: 0.10 * math.sin(x * 0.9) + 0.08 * math.cos(y * 0.8) - 0.30
    hill(ground, -16, 16, -12, 20, lawn)
    for k in range(24):  # path of biscuit
        t = k / 23
        ball(0.9 - 0.7 * t + 0.35 * math.sin(t * 5), -8.6 + 8.2 * t, ground(0, 0) + 0.02, 0.66 - 0.2 * t, biscuit, (1, 1, 0.16))
    rng, z, y0 = random.Random(7), -0.3, 3.4
    for r, h, body, ice, trim in ((3.35, 1.55, dough, pink, white), (2.5, 1.45, vanilla_, mint, white), (1.72, 1.35, rose, choc, pink), (0.98, 1.05, white, pink, white)):
        cyl(0, y0, z - (0.4 if z < 0 else 0), r, h + (0.4 if z < 0 else 0), body, r * 0.985, n=64)
        if body is vanilla_:
            cyl(0, y0, z + h * 0.34, r * 1.004, h * 0.13, straw, r * 1.002, n=64)
        cyl(0, y0, z + h - 0.12, r * 1.06, 0.30, ice, r * 1.0, n=64, bevel=0.10)
        n = int(8 * r / 1.5)
        for k in range(n * 2):
            a = TAU * k / (n * 2) + 0.1
            l = (0.60 if k % 2 else 0.24) * h * (0.75 + 0.3 * rng.random())
            px, py = r * 1.03 * math.cos(a), y0 + r * 1.03 * math.sin(a)
            if py > y0 + r * 0.6:
                continue
            w = TAU * r / (n * 2) * 0.50
            between((px, py, z + h), (px, py, z + h - l), w, ice)
            ball(px, py, z + h - l, w, ice)
        for k in range(int(r * 7)):
            a = TAU * k / int(r * 7)
            ball(r * 0.94 * math.cos(a), y0 + r * 0.94 * math.sin(a), z + h + 0.20, 0.20, trim)
        z += h
    for k in range(5):
        a = TAU * k / 5 + 0.3
        x, y = 0.62 * math.cos(a), y0 + 0.62 * math.sin(a)
        cyl(x, y, z + 0.1, 0.10, 0.75, striped("#ffffff", "#e8202c", 3.4, axis="Z"))
        ball(x, y, z + 1.02, 0.13, mat("#ffc030", emit=5), (1, 1, 1.7))
    for a, r, zz in ((-1.95, 2.95, 1.35), (-0.95, 2.95, 1.35), (-1.4, 2.12, 2.8)):
        ball(r * math.cos(a), y0 + r * math.sin(a), zz + 0.28, 0.27, straw, (1, 1, 1.2))
    # the doughnut
    dx, dy, dz, R, t_ = -3.15, -1.9, 1.62, 1.28, 0.62
    ring(dx, dy, dz, R, t_, mat("#f2709c", 0.35), (90, 0, 14))
    cols = [mat(c, 0.4) for c in ("#fff6e8", "#ffd23a", "#54c8e8", "#7a4cd0", "#5ac86a")]
    for k in range(60):
        a, b = rng.random() * TAU, rng.uniform(-1.2, 1.2)
        q = R + t_ * 1.02 * math.sin(b)
        lx, ly, lz = q * math.cos(a), -t_ * 1.02 * math.cos(b), q * math.sin(a)
        c, s_ = math.cos(math.radians(14)), math.sin(math.radians(14))
        cube(dx + lx * c - ly * s_, dy + lx * s_ + ly * c, dz + lz, 0.26, 0.09, 0.10, cols[k % 5], 0.03, (0, rng.random() * 180, 14))
    # gingerbread house
    hx, hy = 4.6, 3.4
    cube(hx, hy, 0.6, 1.9, 1.9, 1.7, ginger, 0.03)
    gable(hx, hy, 1.42, 1.9, 1.9, 1.1, ginger)
    for s_ in (-1, 1):
        cube(hx + s_ * 0.62, hy, 1.98, 1.75, 2.3, 0.20, mat("#ffd0dc", 0.5), 0.06, (0, s_ * 48, 0))
    cube(hx, hy - 0.97, 0.45, 0.5, 0.08, 0.95, pink, 0.02)
    # sweets in front
    def lolly(x, y, h, r, a, b):
        between((x, y, -0.4), (x, y, h), 0.085, white)
        cyl(x, y, h + r * 0.8, r, 0.26, striped(a, b, 5, "angle"), rot=(90, 0, 8), bevel=0.08)
    lolly(3.55, -2.6, 1.35, 0.72, "#f0902a", "#fff0d8")
    lolly(2.45, -0.9, 1.05, 0.50, "#8a4ce0", "#f4ecff")
    x, y, s_ = -1.35, -4.2, 0.92
    curve([(x, y, -0.4), (x, y, 0.5 * s_), (x, y, 1.45 * s_)] + [(x + (0.42 - 0.42 * math.cos(math.pi * i / 5)) * s_, y, (1.6 + 0.42 * math.sin(math.pi * i / 5)) * s_) for i in range(6)] + [(x + 0.84 * s_, y, 1.35 * s_)], 0.15 * s_, striped("#e8182c", "#ffffff", 2.0, axis="Z"))
    for x, y in ((2.6, -4.6), (-3.4, -5.4)):
        cyl(x, y, -0.32, 0.62, 0.30, biscuit, bevel=0.08)
        for k in range(5):
            a = TAU * k / 5 + x
            ball(x + 0.36 * math.cos(a), y + 0.36 * math.sin(a), 0.02, 0.11, choc)
    lamp("SUN", (-6, -8, 9), 2.5, "#fff6e8", 0.1, (0, 2, 1))
    lamp("SUN", (7, -3, 6), 0.6, "#ffc8dc", 0.2, (0, 2, 1))
    return dict(frame="#e8568e", sat=1.14, contrast=1.08, gain=0.98)


def orrery():
    """The sun with a face in its rings of brass, planets on their arms; below it the checkered balcony with the telescope."""
    begin("#6a5ab0", 0.45, eye=(0, -15, 2.6), look=(0.0, 0, 3.05), lens=57)
    sky = tg.sky_gradient("#1c1250", "#33207a", "#54329a", "#7a4aa8", w=300, h=300)
    x, y = tg.grid(300, 300)
    a_, d = np.arctan2(y - 0.44, x - 0.5), np.hypot(x - 0.5, y - 0.44)
    rays = np.clip(np.cos(a_ * 12) * 4, 0, 1) * np.clip(1 - d / 0.34, 0, 1) ** 1.2
    sky = tg.mix(sky, tg.solid(300, 300, "#d8904a"), np.clip(1 - d / 0.26, 0, 1) ** 1.3 * 0.7)
    sky = tg.mix(sky, tg.solid(300, 300, "#ffb860"), rays * 0.35)
    for sx, sy in ((0.27, 0.45), (0.73, 0.52), (0.36, 0.23), (0.26, 0.60), (0.745, 0.40), (0.50, 0.225), (0.31, 0.36), (0.74, 0.60), (0.69, 0.47)):
        sky = tg.draw(sky, tg.mask_circle(300, 300, sx, sy, 0.0052), "#f0f0ff")
    for sx, sy, r in ((0.285, 0.29, 0.026), (0.725, 0.36, 0.016), (0.30, 0.55, 0.015)):
        sky = tg.draw(sky, tg.mask_poly(300, 300, tg.star_points(sx, sy, r, 0.24, 4)), "#ffffff")
    backdrop(sky, 40, 1.4, 62)
    front, back, dark = mat("#ffd060", 0.3, 0.2, emit=0.25), mat("#a87830", 0.4, 0.3), mat("#8a5a1c", 0.4, 0.7)
    cx, cz, R = 0.0, 3.85, 1.95
    ball(cx, 0, cz, R, mat("#ffb020", 0.6, emit=0.42))
    for k in range(9):  # crown of flames
        a = math.radians(20 + 140 * k / 8)
        q = R + 0.16
        cyl(cx + q * math.cos(a), 0.2, cz + q * math.sin(a), 0.30, 0.72, mat("#ff8a18", 0.5, emit=0.5), 0.0, rot=(0, 90 - math.degrees(a), 0), n=12)
    eye, cheek, white = mat("#1c1018", 0.35), mat("#ff7a50", 0.7, emit=0.2), mat("#ffffff", 0.4, emit=0.5)
    on = lambda u, v, k=1.0: (cx + u, -math.sqrt(max(0.01, R * R - u * u - v * v)) * k, cz + v)
    for s in (-1, 1):
        ball(*on(0.52 * s, 0.36), 0.32, eye, (0.74, 0.4, 1.5))
        ball(*on(0.49 * s - 0.03, 0.58, 1.07), 0.125, white, (1, 0.4, 1.2))
        ball(*on(1.10 * s, -0.24), 0.34, cheek, (1, 0.35, 0.72), (0, 0, 32 * s))
        curve([on(0.26 * s, 1.02, 1.02), on(0.54 * s, 1.14, 1.02), on(0.84 * s, 0.96, 1.02)], 0.09, mat("#9a4a14", 0.6))
    ball(*on(0, -0.06, 1.04), 0.20, mat("#ff9a28", 0.5, emit=0.3))
    curve([on(-0.66, -0.40, 1.01), on(-0.36, -0.74, 1.01), on(0, -0.84, 1.01), on(0.36, -0.74, 1.01), on(0.66, -0.40, 1.01)], 0.12, mat("#8a1a18", 0.5))
    # rings and planets
    def orbit(r, tilt, lean, t):
        c1, s1, c2, s2 = math.cos(math.radians(tilt)), math.sin(math.radians(tilt)), math.cos(math.radians(lean)), math.sin(math.radians(lean))
        def at(deg):
            a = math.radians(deg)
            px, py = r * math.cos(a), r * math.sin(a)
            py, pz = py * c1, py * s1
            return Vector((cx + px * c2 - pz * s2, py, cz - 0.40 + px * s2 + pz * c2))
        n = 72
        for k in range(n):
            p, q = at(k * 360 / n), at((k + 1) * 360 / n)
            between(p, q, t, front if p.y < 0.3 else back)
        return at
    at = orbit(3.05, 20, -10, 0.10)
    ball(*at(212), 0.46, mottled("#2f9a4a", "#7ad0f0", 2.0, 0.4, 0.47, 0.53))
    ball(*at(32), 0.36, mat("#e4443a", 0.4))
    at = orbit(3.85, 21, 12, 0.11)
    p = at(322)
    ball(p.x, p.y, p.z, 0.56, striped("#e8743c", "#ffd49a", 2.6, axis="Z", rough=0.45), rot=(18, 20, 0))
    ring(p.x, p.y, p.z, 0.92, 0.09, mat("#ffe6a8", 0.4, emit=0.3), (22, 20, 0)).scale = (1, 1, 0.4)
    ball(*at(140), 0.42, mat("#a8e8ff", 0.25))
    # comet with a long tail
    head = Vector((1.95, 1.5, 6.75))
    for k in range(30):
        t = k / 29
        ball(head.x + t * 2.3, head.y, head.z + t * 0.50, 0.20 * (1 - t) + 0.02, mat("#c8ecff", emit=2.4 * (1 - t) + 0.3))
    # balcony
    m = mat("#ffffff", 0.35)
    t = m.node_tree
    ch, co = t.nodes.new("ShaderNodeTexChecker"), t.nodes.new("ShaderNodeTexCoord")
    ch.inputs["Color1"].default_value, ch.inputs["Color2"].default_value, ch.inputs["Scale"].default_value = lin("#2450b8"), lin("#f4f4fa"), 1.0
    mp = t.nodes.new("ShaderNodeMapping")
    mp.inputs["Location"].default_value, mp.inputs["Scale"].default_value = (0.5, 0.5, 0.5), (0.72, 0.72, 0.01)
    t.links.new(co.outputs["Object"], mp.inputs[0]); t.links.new(mp.outputs[0], ch.inputs[0]); t.links.new(ch.outputs[0], t.nodes["Principled BSDF"].inputs["Base Color"])
    cube(0, -4.4, -0.1, 16, 9, 0.2, m, 0)
    for k in range(13):
        cyl(-4.8 + 0.8 * k, 0.0, 0.0, 0.09, 0.55, front)
    cube(0, 0.0, 0.62, 14, 0.2, 0.14, front, 0.03)
    # telescope and dome
    navy, tx = mat("#2a3a98", 0.4), -2.75
    cyl(tx, -4.6, 0.0, 0.55, 0.9, back, 0.16)
    a, b = Vector((tx - 1.0, -4.9, 0.95)), Vector((tx + 1.05, -4.2, 2.0))
    between(a, a + (b - a) * 0.40, 0.26, front)
    between(a + (b - a) * 0.36, b, 0.36, navy)
    between(a + (b - a) * 0.95, b + (b - a) * 0.06, 0.43, front)
    between(a + (b - a) * 0.34, a + (b - a) * 0.40, 0.41, front)
    cyl(3.35, -2.2, 0, 1.15, 0.95, mat("#e4e0f0", 0.6), n=24)
    ball(3.35, -2.2, 0.98, 1.14, mat("#2aa4a8", 0.4), (1, 1, 0.92))
    cyl(3.35, -2.2, 0.88, 1.24, 0.15, front, n=32)
    cube(3.1, -3.34, 0.45, 0.34, 0.1, 0.55, mat("#ffe27a", emit=2), 0.03)
    lamp("POINT", (0, -3.2, 3.8), 330, "#ffcf80", 1.0)
    lamp("AREA", (-6, -10, 9), 1500, "#fff0d8", 3, (0, 0, 2))
    lamp("AREA", (7, -4, 5), 400, "#a08aff", 4, (0, 0, 1))
    return dict(frame="#3a5fd0", sat=1.10, contrast=1.08, gain=1.04)


def carnival():
    """The giant wheel in front of the full moon, the big top with its strings of lamps, black firs, a lit way in."""
    begin("#5a48a0", 0.6, eye=(0, -14, 2.0), look=(0.0, 0, 3.45), lens=50)
    sky = tg.sky_gradient("#17124a", "#2c2070", "#4a3496", "#7a5cb4", w=300, h=300)
    x, y = tg.grid(300, 300)
    mx, my, mr = 0.605, 0.375, 0.165
    d = np.hypot(x - mx, y - my)
    sky = tg.mix(sky, tg.solid(300, 300, "#d8b8c0"), np.clip(1 - d / 0.27, 0, 1) ** 1.6 * 0.75)
    sky = tg.draw(sky, tg.mask_circle(300, 300, mx, my, mr), "#fbf0c8")
    for cx, cy, r in ((-0.055, -0.055, 0.026), (0.050, 0.030, 0.034), (0.020, -0.070, 0.015), (-0.045, 0.055, 0.020), (0.085, -0.035, 0.014)):
        sky = tg.draw(sky, tg.mask_circle(300, 300, mx + cx, my + cy, r), "#dcc898")
    for sx, sy in ((0.27, 0.26), (0.36, 0.23), (0.32, 0.37), (0.43, 0.29), (0.735, 0.22), (0.28, 0.46), (0.45, 0.215), (0.75, 0.50)):
        sky = tg.draw(sky, tg.mask_circle(300, 300, sx, sy, 0.0045), "#eef0ff")
    for i in range(34):  # firs
        cx = 0.17 + 0.02 * i
        h = 0.045 + 0.028 * abs(math.sin(i * 2.3))
        sky = tg.draw(sky, tg.mask_poly(300, 300, [(cx - 0.016, 0.70), (cx + 0.016, 0.70), (cx, 0.70 - h - 0.05)]), "#1a1440")
    backdrop(sky, 40, 4.4, 62)
    cube(0, 0, -0.2, 60, 60, 0.2, stones(["#6a64a4", "#5a5492", "#7a74b2"], "#342e60", 0.8, 0.06), 0)
    steel, maroon = mat("#4a3c8c", 0.6), mat("#8a2436", 0.5)
    bulb, amber, gold = mat("#ffdc86", emit=1.15), mat("#ff9c34", emit=1.1), mat("#e0a838", 0.35, 0.2, emit=0.15)
    # the wheel
    wx, wy, wz, R = 0.75, 5.0, 4.75, 3.15
    for dy in (-0.3, 0.3):
        ring(wx, wy + dy, wz, R, 0.13, maroon, (90, 0, 0))
        ring(wx, wy + dy, wz, R * 0.80, 0.07, steel, (90, 0, 0))
        for k in range(12):
            a = TAU * (k + 0.5) / 12
            between((wx, wy + dy, wz), (wx + R * math.cos(a), wy + dy, wz + R * math.sin(a)), 0.055, steel)
        for s in (-1, 1):
            between((wx, wy + dy * 1.6, wz), (wx + s * 1.9, wy + dy * 2.4, 0), 0.14, mat("#3a3484", 0.5))
    ball(wx, wy - 0.5, wz, 0.42, bulb, (1, 0.6, 1))
    for k in range(24):
        a = TAU * k / 24
        ball(wx + R * math.cos(a), wy - 0.5, wz + R * math.sin(a), 0.19, bulb if k % 2 else amber)
    for k in range(12):
        a = TAU * (k + 0.5) / 12
        gx, gz = wx + R * math.cos(a), wz + R * math.sin(a) - 0.34
        ball(gx, wy - 0.3, gz, 0.36, mat("#5a2a4a" if k % 2 else "#3c4a9a", 0.4, emit=0.1), (1, 1, 0.8))
        cyl(gx, wy - 0.3, gz + 0.22, 0.42, 0.24, gold, 0.05)
    # the big top, left
    tx, ty = -2.75, 1.4
    canvas = striped("#a01c2c", "#d8ccc8", 7, "angle", rough=0.7)
    cyl(tx, ty, 0, 2.15, 1.35, canvas, 2.15, n=56)
    cyl(tx, ty, 1.35, 2.45, 1.5, canvas, 0.85, n=56)
    cyl(tx, ty, 2.85, 0.92, 1.05, canvas, 0.0, n=56)
    between((tx, ty, 3.6), (tx, ty, 4.55), 0.05, steel)
    ball(tx, ty, 4.15, 0.20, bulb)
    cube(tx + 0.38, ty, 4.42, 0.72, 0.04, 0.36, mat("#e8303a", 0.5, emit=0.5), 0)
    for k in range(34):
        a = TAU * k / 34
        ball(tx + 2.47 * math.cos(a), ty + 2.47 * math.sin(a), 1.33, 0.10, bulb)
    for k in range(7):  # strings of lamps up to its top
        a = -math.pi * (k + 0.5) / 7
        for i in range(1, 7):
            t = i / 7
            q = lerp_(2.42, 0.92, t)
            ball(tx + q * math.cos(a), ty + q * math.sin(a), 1.42 + 1.55 * t, 0.055, amber)
    cyl(tx + 0.75, ty - 2.02, 0, 0.62, 1.25, mat("#ffc050", emit=1.1), 0.02, n=4)
    # carousel roof, right
    kx, ky = 3.2, 0.4
    cyl(kx, ky, 1.75, 1.72, 0.95, striped("#a01c2c", "#e8dcd0", 6, "angle", rough=0.7), 0.05, n=48)
    cyl(kx, ky, 1.38, 1.76, 0.40, maroon, n=48)
    ball(kx, ky, 2.82, 0.22, bulb)
    cyl(kx, ky, 0, 1.72, 0.28, gold, n=48)
    cyl(kx, ky, 0.2, 0.30, 1.4, gold, n=16)
    for k in range(20):
        a = TAU * k / 20
        ball(kx + 1.80 * math.cos(a), ky + 1.80 * math.sin(a), 1.58, 0.10, bulb if k % 2 else amber)
    for k in range(6):  # its horses, no more than spots of white
        a = TAU * (k + 0.3) / 6
        px, py = kx + 1.25 * math.cos(a), ky + 1.25 * math.sin(a)
        cyl(px, py, 0.25, 0.04, 1.2, gold)
        ball(px, py, 0.78, 0.26, mat("#f4ece4", 0.5, emit=0.2), (1.35, 0.6, 0.75))
        ball(px - 0.32, py, 1.02, 0.14, mat("#f4ece4", 0.5, emit=0.2), (1.2, 0.7, 1.2))
    # string of coloured bulbs across the way, and two lanterns
    prev = None
    for i in range(15):
        t = i / 14
        p = (-5.2 + t * 10.4, -5.2, 5.75 - 0.85 * math.sin(math.pi * t))
        ball(p[0], p[1], p[2] - 0.14, 0.17, mat(("#ffe0a0", "#ff6a4a", "#ffb838")[i % 3], emit=1.1))
        if prev:
            between(prev, p, 0.026, mat("#1a1430", 0.6))
        prev = p
    for x0 in (-0.55, 1.35):
        between((x0, -2.2, 0), (x0, -2.2, 1.25), 0.06, mat("#1a1430", 0.6))
        ball(x0, -2.2, 1.45, 0.20, bulb)
        lamp("POINT", (x0, -2.6, 1.4), 45, "#ffc060", 0.2)
    # one of those who live here
    ghost, gx, gy, gz = mat("#e8e4fa", 0.8, emit=0.12), 0.45, -5.0, 0.86
    ball(gx, gy, gz, 0.60, ghost)
    for s in (-1, 1):
        ball(gx + s * 0.17, gy - 0.55, gz + 0.14, 0.11, mat("#181020", 0.3), (0.75, 0.5, 1.4))
        ball(gx + s * 0.60, gy - 0.12, gz - 0.02, 0.17, ghost, (1, 0.7, 0.8))
    ball(gx, gy - 0.50, gz - 0.20, 0.20, mat("#a81c38", 0.4), (1, 0.5, 0.6))
    lamp("SUN", (5, 6, 8), 0.8, "#b0a8ff", 0.05, (0, 0, 1))
    lamp("AREA", (-3, -10, 8), 1150, "#c8b8ff", 4, (0, 1, 2))
    lamp("AREA", (-0.6, -8, 0.6), 260, "#ffb060", 2, (0, 1.6, 2))
    return dict(frame="#7a3cc0", sat=1.10, contrast=1.08, gain=1.04)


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
HIGH = 63  # rows: the two halves of 32 share the one in the middle, or the filter would show a cut there


def moulding(color):
    """64 x 63 with a frame of 5 texels, lit from the top left like the original ones."""
    img = np.zeros((HIGH, 64, 3), np.float32)
    base = tg.rgb(color)
    ring_ = [0.16, 0.62, 1.30, 0.86, 0.30]  # from the outside inwards
    ring2 = [0.12, 0.42, 0.80, 1.18, 0.38]  # lower right
    for y in range(HIGH):
        for x in range(64):
            top, left, down, right = y, x, HIGH - 1 - y, 63 - x
            d = min(top, left, down, right)
            if d < 5:
                k = (ring_ if min(top, left) <= min(down, right) else ring2)[d]
                img[y, x] = np.clip(base * k + max(0, k - 1) * 0.75, 0, 1)
    return img


def shrink(big, h, w):
    """Averages the pixels that fall on each texel, also parts of pixels."""
    def weights(n, m):
        out = np.zeros((m, n), np.float32)
        for i in range(m):
            lo, hi = i * n / m, (i + 1) * n / m
            for j in range(int(lo), min(n, math.ceil(hi))):
                out[i, j] = min(hi, j + 1) - max(lo, j)
        return out / out.sum(1, keepdims=True)
    return np.einsum("ij,jkc,lk->ilc", weights(big.shape[0], h), big, weights(big.shape[1], w))


def finish(big, frame, sat=1.1, contrast=1.05, gain=1.0):
    """big: the render. 54 x 53 with a little extra bite, inside a painted moulding; 64 x 63 without one."""
    h, w = (HIGH - 10, 54) if frame else (HIGH, 64)
    small = np.clip(shrink(big ** 2.2, h, w), 0, None) ** (1 / 2.2)
    soft = (small + np.roll(small, 1, 0) + np.roll(small, -1, 0) + np.roll(small, 1, 1) + np.roll(small, -1, 1)) / 5
    small[1:-1, 1:-1] += (small - soft)[1:-1, 1:-1] * 0.55
    grey = small.mean(2, keepdims=True)
    small = (grey + (small - grey) * sat - 0.5) * contrast + 0.5
    if not frame:
        return np.clip(small * gain, 0, 1)
    img = moulding(frame)
    img[5:5 + h, 5:59] = np.clip(small * gain, 0, 1)
    return img


def c_bytes(img):
    v = np.clip(np.round(img * 31), 0, 31).astype(int)
    w = (v[..., 0] << 11 | v[..., 1] << 6 | v[..., 2] << 1 | 1).ravel()
    vals = [b for p in w for b in (p >> 8, p & 255)]
    return "\n".join("    " + " ".join(f"0x{b:02X}," for b in vals[i:i + 32]) for i in range(0, len(vals), 32))


def main():
    out = ["// Painted by expansion/levels/castle/paintings.py: 64 x 63, RGBA16, each in two halves of 32 rows that share row 31.\n"]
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
        for half, part in (("bottom", img[31:63]), ("top", img[:32])):
            out.append(f"ALIGNED8 static const Texture wing_picture_{i}_{half}[] = {{ // {name}\n{c_bytes(part)}\n}};\n")
    OUT.write_text("\n".join(out))
    if PREVIEW:
        tg.write_png(str(PREVIEW / "pictures.png"), np.concatenate([np.pad(s, ((2, 2), (2, 2), (0, 0)), constant_values=0.4) for s in sheet], 1), 6)


main()
