"""What every room of the wing is made of: walls with doors, windows and paintings in them, floors, mouldings.

Walls are laid out in their own frame: u to the right and y up as seen from the room, `out` towards the viewer.
Holes, bands and lamps share one grid of vertices per wall, so there are no cracks between the pieces.
"""
import math

from mesh import polygon_normal
from sm64kit import Mesh, box, cbox, fence, quad, sphere, sweep, lerp

DOOR_W, DOOR_H = 154, 256   # like every door of the castle
WALL = 102                  # thickness of a wall with a door in it
PAINTING = 614
PAINTING_Y = 102            # painting above the floor: Mario has to jump in
STEP, TREAD = 25.6, 51.2    # stairs of the castle


def tint(mesh, color):
    """Multiplies face colours. color: (r, g, b) or a function of the point."""
    out = mesh.copy()
    for f in out.faces:
        cols = [(1, 1, 1)] * len(f.pts) if f.col is None else list(f.col) if isinstance(f.col[0], (tuple, list)) else [f.col] * len(f.pts)
        f.col = [tuple(a * b for a, b in zip(c, color(p) if callable(color) else color)) for c, p in zip(cols, f.pts)]
    return out


class Wall:
    """A flat wall of width w whose middle stands at (cx, cz) and which faces yaw."""

    def __init__(self, cx, cz, yaw, w, base=0):
        self.cx, self.cz, self.yaw, self.w, self.base = cx, cz, yaw, w, base
        self.holes, self.arches = [], []

    def put(self, mesh, u=0, y=0, out=0):
        """Something modelled around (0, 0, 0), facing +z, onto the wall."""
        return mesh.move(u, y, out).rot_y(self.yaw).move(self.cx, self.base, self.cz)

    def at(self, u=0, y=0, out=0):
        s, c = math.sin(math.radians(self.yaw)), math.cos(math.radians(self.yaw))
        return self.cx + u * c + out * s, self.base + y, self.cz - u * s + out * c

    def hole(self, u, y, w, h):
        self.holes.append((u - w / 2, u + w / 2, y, y + h))
        return self

    def door(self, u=0):
        return self.hole(u, 0, DOOR_W, DOOR_H)

    def painting(self, u=0, y=PAINTING_Y, size=PAINTING):
        return self.hole(u, y, size, size)

    def window(self, u, y, w, h, rise=0):
        """rise: height of the round top, inside h."""
        self.hole(u, y, w, h)
        if rise:
            self.arches.append((u, y + h - rise, w / 2, rise))
        return self

    @staticmethod
    def band(bands, y):
        """Where the texture starts at height y, and its material."""
        b = next((b for b in bands if b[0] <= y < b[1]), bands[0])
        return b[0] + (b[3] if len(b) > 3 else 0), b[2]

    def mesh(self, bands, us=(), ys=(), bottom=-30, off=0):
        """bands: (from y, to y, material, shift of the texture upwards: optional) from bottom to top. The lowest one starts at `bottom`
        to close the seam with the floor. off: shift of the texture to the right."""
        half = self.w / 2
        cu = sorted({-half, half, *us, *(h[0] for h in self.holes), *(h[1] for h in self.holes)})
        top = bands[-1][1]
        cy = sorted({bottom, 0, *ys, *(b[0] for b in bands), top, *(h[2] for h in self.holes), *(h[3] for h in self.holes)})
        cu = [u for u in cu if -half <= u <= half]
        cy = [y for y in cy if bottom <= y <= top]
        out = Mesh()
        for y0, y1 in zip(cy, cy[1:]):
            my = (y0 + y1) / 2
            b0, mat = self.band(bands, my)
            for u0, u1 in zip(cu, cu[1:]):
                mu = (u0 + u1) / 2
                if any(h[0] < mu < h[1] and h[2] < my < h[3] for h in self.holes):
                    continue
                out.face((u0, y0, 0), (u1, y0, 0), (u1, y1, 0), (u0, y1, 0), mat=mat,
                         uv=[(u0 + half + off, y0 - b0), (u1 + half + off, y0 - b0), (u1 + half + off, y1 - b0), (u0 + half + off, y1 - b0)])
        for u, y, r, rise in self.arches:  # the two corners above a round window
            b0, mat = self.band(bands, y + 1)
            n = 5
            for s in (-1, 1):
                pts = [(u + s * r * math.cos(math.pi / 2 * i / n), y + rise * math.sin(math.pi / 2 * i / n)) for i in range(n + 1)]
                corner = (u + s * r, y + rise)
                for a, b in zip(pts, pts[1:]):
                    tri = [corner, a, b] if s < 0 else [corner, b, a]
                    out.face(*[(p[0], p[1], 0) for p in tri], mat=mat, uv=[(p[0] + half + off, p[1] - b0) for p in tri])
        return self.put(out)

    def reveal(self, u, y, w, h, depth, mat, rise=0, sill=None):
        """The inside faces of a hole."""
        r = w / 2
        pts = [(-r, 0), (-r, h - rise)]
        if rise:
            pts += [(-r * math.cos(math.pi * i / 10), h - rise + rise * math.sin(math.pi * i / 10)) for i in range(1, 10)]
            pts += [(r, h - rise)]
        else:
            pts += [(r, h)]
            pts[1] = (-r, h)
        pts += [(r, 0)]
        out, run = Mesh(), 0
        for a, b in zip(pts, pts[1:]):
            l = math.hypot(b[0] - a[0], b[1] - a[1])
            out.face((a[0], a[1], 0), (a[0], a[1], -depth), (b[0], b[1], -depth), (b[0], b[1], 0), mat=mat,
                     uv=[(run, 0), (run, depth), (run + l, depth), (run + l, 0)])
            run += l
        if sill:
            out.face((-r, 0, 0), (r, 0, 0), (r, 0, -depth), (-r, 0, -depth), mat=sill)
        return self.put(out, u, y)


def doorway(wall, u, mat, floor, depth=WALL):
    """Jambs, lintel and threshold of a door opening."""
    return wall.reveal(u, 0, DOOR_W, DOOR_H, depth, mat) + wall.put(
        quad((-DOOR_W / 2, 0, 0), (DOOR_W / 2, 0, 0), (DOOR_W / 2, 0, -depth), (-DOOR_W / 2, 0, -depth), floor), u)


def slab(xs, zs, y, mat, skip=None, up=True):
    """A floor (or, with up=False, a ceiling) on a grid of lines. mat: name or function of the cell's centre."""
    out, xs, zs = Mesh(), sorted(set(xs)), sorted(set(zs))
    for x0, x1 in zip(xs, xs[1:]):
        for z0, z1 in zip(zs, zs[1:]):
            mx, mz = (x0 + x1) / 2, (z0 + z1) / 2
            if skip and skip(mx, mz):
                continue
            pts = [(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)]
            out.face(*(pts if up else pts[::-1]), mat=mat(mx, mz) if callable(mat) else mat)
    return out


def steps(a, b, n):
    return [lerp(a, b, i / n) for i in range(n + 1)]


def moulding(path, profile, mat, closed=False):
    """A profile of (out, up) points along a wall. The path runs with the room on its right-hand side... see `rail`."""
    return sweep(profile, path, mat, closed=closed)


def rail(wall, y, h, d, mat, u0=None, u1=None, gaps=()):
    """A straight bar on a wall: skirting, dado rail, cornice. gaps: (u0, u1) left out, for doors."""
    u0, u1 = -wall.w / 2 if u0 is None else u0, wall.w / 2 if u1 is None else u1
    out, cuts = Mesh(), sorted(gaps)
    at = u0
    for g0, g1 in cuts + [(u1, u1)]:
        if g0 > at:
            out += box(at, y, 0, g0, y + h, d, mat, skip=("back",))
        at = g1
    return wall.put(out)


def frame(w, h, t, d, mat, inner=None):
    """A picture frame around a w x h opening centred on (0, 0): t wide, d deep, bevelled towards the picture."""
    out = Mesh()
    prof = [(0, 0), (0, d * 0.55), (t * 0.35, d), (t * 0.75, d), (t, d * 0.6), (t, 0)]  # from the picture outwards
    corners = [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    signs = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for i in range(4):
        (ax, ay), (bx, by) = corners[i], corners[(i + 1) % 4]
        (asx, asy), (bsx, bsy) = signs[i], signs[(i + 1) % 4]
        run = 0
        for (o0, d0), (o1, d1) in zip(prof, prof[1:]):
            l = math.hypot(o1 - o0, d1 - d0)
            p = [(ax + asx * o0, ay + asy * o0, d0), (ax + asx * o1, ay + asy * o1, d1),
                 (bx + bsx * o1, by + bsy * o1, d1), (bx + bsx * o0, by + bsy * o0, d0)]
            size = math.hypot(bx - ax, by - ay)
            out.face(*p, mat=mat, uv=[(0, run), (0, run + l), (size, run + l), (size, run)])
            run += l
    return out


def outward(mesh):
    """Turns the faces of a convex body so that all of them look outwards."""
    pts = [p for f in mesh.faces for p in f.pts]
    mid, out = [sum(p[i] for p in pts) / len(pts) for i in range(3)], Mesh()
    for f in mesh.faces:
        n = polygon_normal(f.pts)
        one = Mesh([f])
        out += one if sum(n[i] * (f.pts[0][i] - mid[i]) for i in range(3)) >= 0 else one.flip()
    return out


def balustrade(path, h=92, posts=(), post="column", knob=None):
    """The castle's white balusters with their wooden rail along a path of (x, y, z). posts: which corners get a post (material `post`),
    with a flat cap or a round `knob`.
    Returns what one sees and what stops Mario."""
    see, stop = fence(path, h, "baluster"), Mesh()
    for (ax, ay, az), (bx, by, bz) in zip(path, path[1:]):
        l = math.hypot(bx - ax, bz - az)
        nx, nz = (bz - az) / l, -(bx - ax) / l
        for w, y0, y1, out in ((7, h - 12, h + 2, see), (14, -10, h, stop)):
            c = lambda x, y, z, s, k: (x + nx * w * s, y + k, z + nz * w * s)
            a0, a1, b0, b1 = (lambda k: c(ax, ay, az, -1, k)), (lambda k: c(ax, ay, az, 1, k)), (lambda k: c(bx, by, bz, -1, k)), (lambda k: c(bx, by, bz, 1, k))
            m = Mesh().face(a0(y1), a1(y1), b1(y1), b0(y1), mat="wood")  # top, two sides, both ends
            m.face(a1(y0), b1(y0), b1(y1), a1(y1), mat="wood").face(b0(y0), a0(y0), a0(y1), b0(y1), mat="wood")
            m.face(a0(y0), a1(y0), a1(y1), a0(y1), mat="wood").face(b1(y0), b0(y0), b0(y1), b1(y1), mat="wood")
            out += outward(m)
    for i in posts:
        x, y, z = path[i]
        see += cbox(x, y - 30, z, 30, h + 44, 30, post, skip=("bottom",)) + (sphere(x, y + h + 32, z, 23, 8, 6, knob) if knob else cbox(x, y + h + 14, z, 40, 10, 40, post))
        stop += cbox(x, y - 30, z, 34, h + 50, 34)
    return see, stop


def clipped(pts, inside):
    """The part of a polygon where every function of `inside` is at least 0 (Sutherland and Hodgman; straight edges only)."""
    for f in inside:
        out = []
        for a, b in zip(pts, pts[1:] + pts[:1]):
            fa, fb = f(a), f(b)
            if fa >= 0:
                out.append(a)
            if (fa < 0) != (fb < 0) and abs(fa - fb) > 1e-9:
                t = fa / (fa - fb)
                out.append(tuple(p + (q - p) * t for p, q in zip(a, b)))
        pts = out
    return pts


def inside_of(outline):
    """One function per side of a convex room, outline: its corners (x, z). Each gives the distance of a point from that wall, > 0 inside."""
    n = len(outline)
    mx, mz = sum(p[0] for p in outline) / n, sum(p[1] for p in outline) / n
    sides = []
    for (ax, az), (bx, bz) in zip(outline, outline[1:] + outline[:1]):
        l = math.hypot(bz - az, ax - bx)
        nx, nz = (bz - az) / l, (ax - bx) / l
        k = 1 if (mx - ax) * nx + (mz - az) * nz > 0 else -1
        sides.append(lambda p, ax=ax, az=az, nx=nx * k, nz=nz * k: (p[0] - ax) * nx + (p[2] - az) * nz)
    return sides


def trim(area, room, outline):
    """What every room needs in the end, so that nothing gets out through its walls:
    - The floors of all invisible bodies end at the walls. Where there's no floor behind a wall Mario can't get through it, however thin
      it is: the game takes the step back. Prints what is left behind the walls: that has to be a way on, or a sill
      nobody can stand on.
    - The backs of furniture that stands against a wall go: they push whoever comes near, Mario (50 units) or the camera (100 units), out
      through the wall. Nobody sees them. An invisible body less than 102 away from a wall grows up to it first."""
    sides = inside_of(outline)
    away = [tuple(s((x, 0, z)) - s((0, 0, 0)) for x, z in ((1, 0), (0, 1))) for s in sides]  # which way is in
    for part in area.parts:
        if not part.col or part.room != room:
            continue
        lo, hi = part.mesh.bounds()
        beside = any(s([(a + b) / 2 for a, b in zip(lo, hi)]) < -50 for s in sides)  # stands in a side room
        if not beside:
            if not part.vis and part.name.endswith("_solid"):
                for s, (ix, iz) in zip(sides, away):
                    near = {p for f in part.mesh.faces for n in [polygon_normal(f.pts)] if n[0] * ix + n[2] * iz < -0.7 and all(0 < s(p) < 102 for p in f.pts) for p in f.pts}
                    for f in part.mesh.faces:
                        f.pts = [(p[0] - s(p) * ix, p[1], p[2] - s(p) * iz) if p in near else p for p in f.pts]
            back = lambda f, n: any(n[0] * ix + n[2] * iz < -0.7 and all(-260 < s(p) < 25 for p in f.pts) for s, (ix, iz) in zip(sides, away))
            faces = [f for f in part.mesh.faces if not back(f, polygon_normal(f.pts))]
            if len(faces) < len(part.mesh.faces):
                print(f"  backs left out in area {area.index}, room {room}: {part.name}, {len(part.mesh.faces) - len(faces)} of {len(part.mesh.faces)}")
            part.mesh.faces = faces
        if not part.vis and part.name.endswith("_solid") and not beside:
            faces = []
            for f in part.mesh.faces:
                if abs(polygon_normal(f.pts)[1]) > 0.01 and any(s(p) < 0 for s in sides for p in f.pts):
                    pts = clipped(list(f.pts), sides)
                    if len(pts) < 3:
                        continue
                    f.pts, f.uv, f.col = pts, None, None
                faces.append(f)
            part.mesh.faces = faces
        out = [-min(s(p) for s in sides) for f in part.mesh.faces if polygon_normal(f.pts)[1] > 0.01 and (not part.vis or area.level.materials[f.mat]["collide"]) for p in f.pts]
        if out and max(out) > 1 and not beside:
            print(f"  floor behind the walls of area {area.index}, room {room}: {part.name}, {max(out):.0f} deep")


class Lowered:
    """An area whose things all go `dy` higher (lower, if negative): for a room with its floor at another height."""

    def __init__(self, area, dy):
        self.area, self.dy = area, dy

    def add(self, name, mesh, *args, **kw):
        self.area.add(name, mesh.move(0, self.dy, 0), *args, **kw)
        return self

    def collision(self, name, mesh, *args, **kw):
        self.area.collision(name, mesh.move(0, self.dy, 0), *args, **kw)
        return self

    def obj(self, model, behavior, pos, *args, **kw):
        self.area.obj(model, behavior, (pos[0], pos[1] + self.dy, pos[2]), *args, **kw)
        return self

    def light(self, x, y, z, *args, **kw):
        self.area.light(x, y + self.dy, z, *args, **kw)
        return self

    def __getattr__(self, name):
        return getattr(self.area, name)


class Room:
    """Collects the parts of one room and gives them its colour of light. moods: other colours for some materials."""

    def __init__(self, level, area, index, mood=(1, 1, 1), moods=None):
        self.L, self.a, self.index, self.mood, self.moods = level, area, index, mood, moods or {}

    def add(self, name, mesh, mood=True, **kw):
        if mood:
            out = Mesh()
            for f in mesh.faces:
                out += tint(Mesh([f]), self.moods.get(f.mat, self.mood))
            mesh = out
        self.a.add(f"r{self.index}_{name}", mesh, room=self.index, **kw)
        return self

    def pane(self, name, wall, u, y, w, h, out=-30):
        """What stops Mario in a window: the glass itself is only a picture. The camera stays in the room and out of the recess."""
        self.a.collision(f"r{self.index}_{name}_pane", wall.put(quad((-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, h, 0), (-w / 2, h, 0)), u, y, out), room=self.index)
        return self.no_camera(name, wall, u, y, w, h)

    def no_camera(self, name, wall, u, y, w, h):
        """Closes a hole in a wall for the camera and for nobody else."""
        self.a.collision(f"r{self.index}_{name}_camera", wall.put(quad((-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, h, 0), (-w / 2, h, 0)), u, y), "SURFACE_CAMERA_BOUNDARY", room=self.index)
        return self

    def prop(self, name, mesh, solid=None, **kw):
        """Something to look at with simple collision of its own (solid: a mesh, or None for nothing)."""
        self.add(name, mesh, col=False, **kw)
        if solid is not None:
            self.a.collision(f"r{self.index}_{name}_solid", solid, room=self.index)
        return self

    def painting(self, wall, pid, node_star, node_death, exit_node, level_name, u=0, floor_mat="floor", size=PAINTING, y=PAINTING_Y,
                 stand=520, stand_y=0):
        """The floor strips, warps and markers of one painting. The wall needs wall.painting(u) before wall.mesh().
        stand, stand_y: where Mario comes out after leaving the course from the pause menu.
        Returns the strip in front (u0, u1, depth) that the floor has to leave open."""
        s3 = [u - size / 2 + size * i / 3 for i in range(4)]
        for i in range(3):
            strip = quad((s3[i], 0, 102), (s3[i + 1], 0, 102), (s3[i + 1], 0, 0), (s3[i], 0, 0), floor_mat)
            self.add(f"wobble_{pid}_{i}", wall.put(strip), surface=f"SURFACE_PAINTING_WOBBLE_{0xA6 + pid * 3 + i:02X}")
            back = quad((s3[i], 0, -31), (s3[i + 1], 0, -31), (s3[i + 1], 0, -410), (s3[i], 0, -410))
            self.a.collision(f"r{self.index}_warp_{pid}_{i}", wall.put(back), f"SURFACE_PAINTING_WARP_{0xD3 + pid * 3 + i:02X}", room=self.index)
        gap = quad((s3[0], 0, 0), (s3[3], 0, 0), (s3[3], 0, -31), (s3[0], 0, -31))
        self.a.collision(f"r{self.index}_gap_{pid}", wall.put(gap), room=self.index)
        # the wall has a hole here: only for Mario, not for the camera behind him when he has come out
        shut = quad((s3[0], y, 0), (s3[3], y, 0), (s3[3], y + size, 0), (s3[0], y + size, 0))
        self.a.collision(f"r{self.index}_camera_{pid}", wall.put(shut), "SURFACE_CAMERA_BOUNDARY", room=self.index)
        x, my, z = wall.at(u, y + size / 2, -200)
        for node, bhv in ((node_star, "bhvPaintingStarCollectWarp"), (node_death, "bhvPaintingDeathWarp")):
            self.a.obj("MODEL_NONE", bhv, (x, my, z), wall.yaw + 180, f"0x00{node:02X}0000")
        self.a.obj("MODEL_NONE", "bhvInstantActiveWarp", wall.at(u, stand_y, stand), wall.yaw, f"0x00{exit_node:02X}0000", note="exit course")
        px, py, pz = wall.at(u - size / 2, y, -1.4)
        self.L.paintings.append((pid, wall.yaw % 360, px, py + getattr(self.a, "dy", 0), pz, size))
        area, nodes = self.a.index, self.L.nodes.setdefault(self.a.index, [])
        nodes += [f"PAINTING_WARP_NODE(/*id*/ 0x{pid * 3 + i:02X}, /*destLevel*/ {level_name}, /*destArea*/ 0x01, /*destNode*/ 0x0A, /*flags*/ WARP_NO_CHECKPOINT)," for i in range(3)]
        nodes += [f"WARP_NODE(/*id*/ 0x{n:02X}, /*destLevel*/ LEVEL_CASTLE, /*destArea*/ 0x{area:02X}, /*destNode*/ 0x{n:02X}, /*flags*/ WARP_NO_CHECKPOINT)," for n in (exit_node, node_star, node_death)]
        self.L.exits.append((level_name, area, exit_node))
        self.a.node("GEO_ASM(0, geo_painting_update),", f"GEO_ASM(PAINTING_ID({pid}, 3), geo_painting_draw),", room=self.index)
