"""Area 2: the icing slide, a track that winds down through a hollow inside the cake.

ROUTE holds the main track, CHUTE the short cut. Both are (x, z, slope of the part that follows); heights follow from the slopes."""
import math

import pathlib
import sys

sys.path.append(str(pathlib.Path(__file__).resolve().parents[2] / "kit"))
from mesh import *  # noqa: E402,F403

TOP_Y = 6500                    # floor at the start
R_HALL = 7950                   # the hollow
WIDTH = 1000                    # floor between the kerbs
STEP = 620                      # one ring of the track


def _p(r, t):
    return r * math.sin(math.radians(t)), r * math.cos(math.radians(t))


def _route():
    pts = [(*_p(6400, -6), .0), (*_p(6400, 2), .09)]
    wave = [6400, 6100, 5300, 5500, 6400, 6500, 5700, 5200, 5900, 6500, 6200, 5300]
    for i, r in enumerate(wave):                                    # once round the outside
        pts.append((*_p(r, 16 + 25 * i), .115 if i else .10))
    pts += [(*_p(4300, 318), .12), (*_p(3000, 345), .12)]
    for i in range(13):                                             # round the pillar, more than one and a half times
        pts.append((*_p(2550, 375 + 45 * i), .115))
    pts += [(-1980, -1500, .13), (-2900, 250, .15), (-4000, 1650, .15), (-5450, 1950, .14), (-6480, 900, .13), (*_p(6400, 262), .12)]   # out again, the other way round
    wave = [5900, 5200, 5600, 6400, 6500, 5800, 5100, 5400, 6300, 6450, 5900, 6200]
    for i, r in enumerate(wave):
        pts.append((*_p(r, 238 - 25 * i), .115))
    pts += [(*_p(6300, 238 - 300), .06), (*_p(6200, 238 - 312), .0)]
    return pts


ROUTE = _route()


def resample3(pts, step):
    """Even steps along a line of (x, z, slope) -> [(x, z, slope)]"""
    fine = []
    for i in range(len(pts) - 1):
        p = [pts[max(0, min(len(pts) - 1, i + k))] for k in (-1, 0, 1, 2)]
        for s in range(24):
            t = s / 24
            c = [0.5 * (2 * p[1][k] + (p[2][k] - p[0][k]) * t + (2 * p[0][k] - 5 * p[1][k] + 4 * p[2][k] - p[3][k]) * t * t +
                        (3 * p[1][k] - p[0][k] - 3 * p[2][k] + p[3][k]) * t ** 3) for k in (0, 1)]
            fine.append((*c, p[1][2] + (p[2][2] - p[1][2]) * t))
    fine.append(pts[-1])
    length_ = sum(math.dist(a[:2], b[:2]) for a, b in zip(fine, fine[1:]))
    n = max(2, round(length_ / step))
    out, d, k = [fine[0]], 0.0, 0
    for a, b in zip(fine, fine[1:]):
        l = math.dist(a[:2], b[:2])
        while len(out) < n and d + l >= len(out) * length_ / n:
            t = (len(out) * length_ / n - d) / l
            out.append(tuple(a[c] + (b[c] - a[c]) * t for c in range(3)))
        d += l
    out.append(fine[-1])
    return out


def stations(pts, y, step=STEP):
    """-> [(x, y, z)], sideways slope of each (positive: right side low)"""
    q = resample3(pts, step)
    out = [(q[0][0], y, q[0][1])]
    for a, b in zip(q, q[1:]):
        y -= (a[2] + b[2]) / 2 * math.dist(a[:2], b[:2])
        out.append((b[0], y, b[1]))
    turn = [0.0]
    for a, b, c in zip(out, out[1:], out[2:]):
        d0, d1 = math.atan2(b[0] - a[0], b[2] - a[2]), math.atan2(c[0] - b[0], c[2] - b[2])
        t = -((d1 - d0 + math.pi) % math.tau - math.pi)
        turn.append(t / (math.dist(a, c) / 2))                      # 1 / radius, positive to the right
    turn.append(0.0)
    bank = [max(-.16, min(.16, 460 * t)) for t in turn]
    for _ in range(2):
        bank = [(bank[max(0, i - 1)] + bank[i] * 2 + bank[min(len(bank) - 1, i + 1)]) / 4 for i in range(len(bank))]
    return out, bank


DEATH = -8700                   # works 2048 above itself: 540 below the last biscuit, so that a hop over its edge is not the end yet
FORK, MERGE = 38, 56            # rings of the main track where the short cut leaves and comes back
JUMP = 105                      # ring in front of the gap
GAP, FALL = 270, 300
BUMPERS = [(13, -170), (24, 170), (60, 170), (73, -170), (85, 170), (97, -170), (113, 170), (127, -170), (141, 170), (155, -170)]     # ring, units to the right


def side(a, b):
    """Unit vector to the right of the way from a to b."""
    dx, dz = b[0] - a[0], b[2] - a[2]
    l = math.hypot(dx, dz)
    return -dz / l, dx / l


def chute(P):
    """Short cut: narrow, low kerbs. Starts under the inner edge of the main track, ends above its inner edge."""
    s0, s1 = side(P[FORK - 1], P[FORK]), side(P[MERGE - 1], P[MERGE])
    k = 1 if (s0[0] * P[FORK][0] + s0[1] * P[FORK][2]) < 0 else -1            # inside of the turn
    off = lambda i, d: (P[i][0] + side(P[i - 1], P[i + 1])[0] * d * k, P[i][2] + side(P[i - 1], P[i + 1])[1] * d * k)
    a, b, c = off(FORK - 2, 835), off(FORK, 845), off(MERGE, 960)
    pts = [(*a, 0), (*b, 0), (-3830, -2500, 0), (-4050, -900, 0), (-3600, 700, 0), (*c, 0)]
    q = resample3(pts, 520)
    l = sum(math.dist(u[:2], v[:2]) for u, v in zip(q, q[1:]))
    y0, y1 = P[FORK - 2][1] - 170, P[MERGE][1] + 330
    return stations([(x, z, (y0 - y1) / l) for x, z, _ in pts], y0, 520)


# -- shapes -------------------------------------------------------------------------------------------------------
def rings(P, bank, width, kerb, open_right=(), open_left=(), low=130, zig=0):
    """Cross-sections of a track. kerb: (width, height) or None. zig: how far every second ring hangs down further."""
    out = []
    w = width / 2
    for i, p in enumerate(P):
        a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]
        sx, sz = side(a, b)
        s = bank[i] if bank else 0.0
        at = lambda d, y: (p[0] + sx * d, p[1] - d * s + y, p[2] + sz * d)
        deep = low + (zig if i % 2 else 0)
        k, h = kerb or (0, 0)
        out.append(dict(floor=[at(-w, 0), at(0, 0), at(w, 0)],
                        left=[at(-w - k, -deep), at(-w - k, h - 20), at(-w - k * .5, h), at(-w, h - 24), at(-w, 0)],
                        right=[at(w, 0), at(w, h - 24), at(w + k * .5, h), at(w + k, h - 20), at(w + k, -deep)],
                        left0=[at(-w, -deep), at(-w, 0)], right0=[at(w, 0), at(w, -deep)]))
    return out


def track(P, bank, width, floor, kerb, kerb_mat, under, open_left=(), open_right=(), zig=90, first=0):
    """-> (what is seen, what is solid)"""
    from shapes import facing
    R = rings(P, bank, width, kerb, zig=zig)
    vis, col, run = Mesh(), Mesh(), 0.0
    for i, (A, B) in enumerate(zip(R, R[1:])):
        l = math.dist(P[i], P[i + 1])
        up = (0, 1, 0)
        for j in (0, 1):
            u0, u1 = j * width / 2, (j + 1) * width / 2
            q = [A["floor"][j], A["floor"][j + 1], B["floor"][j + 1], B["floor"][j]]
            vis += facing(q, up, mat=floor, uv=[(u0, run), (u1, run), (u1, run + l), (u0, run + l)], smooth=True)
        col += facing([A["floor"][0], A["floor"][2], B["floor"][2], B["floor"][0]], up)
        sx, sz = side(P[i], P[i + 1])
        n = i + first
        for name, opened, s in (("left", n in open_left, -1), ("right", n in open_right, 1)):
            key = name + "0" if opened or not kerb else name
            if kerb and i and opened != (n - 1 in (open_left if name == "left" else open_right)):      # the kerb begins or ends here
                cap_ = [(A[name][j], ((j * 40) % 120, j * 30)) for j in range(len(A[name]))]
                f = facing([c for c, _ in cap_], (sz, 0, -sx) if not opened else (-sz, 0, sx), mat=kerb_mat, uv=[u for _, u in cap_])
                vis += f
                col += f
            a, b = A[key], B[key]
            v = 0.0
            for j in range(len(a) - 1):
                q = [a[j], a[j + 1], b[j + 1], b[j]]
                h = math.dist(a[j], a[j + 1])
                outer = (j == 0) if name == "left" else (j == len(a) - 2)
                inner = not outer and ((j == len(a) - 2) if name == "left" else (j == 0))
                d = (sx * s, 0, sz * s) if outer else ((-sx * s, 0, -sz * s) if inner else up)
                m = under if outer else kerb_mat
                if outer:
                    top_first = name == "right"
                    uv = [(run, .06 if top_first else .985), (run, .985 if top_first else .06), (run + l, .985 if top_first else .06), (run + l, .06 if top_first else .985)]
                    uv = [(x, 1 - y) for x, y in uv]
                else:
                    uv = [(v, run), (v + h, run), (v + h, run + l), (v, run + l)]
                f = facing(q, d, mat=m, uv=uv)
                vis += f
                col += f
                v += h
        q = [A["left" if kerb and n not in open_left else "left0"][0], A["right" if kerb and n not in open_right else "right0"][-1],
             B["right" if kerb and n not in open_right else "right0"][-1], B["left" if kerb and n not in open_left else "left0"][0]]
        vis += facing(q, (0, -1, 0), mat="track_under", uv=[(0, run), (width, run), (width, run + l), (0, run + l)])
        run += l
    for ring_, s in ((R[0], -1), (R[-1], 1)):                       # the ends
        a, b = (P[0], P[1]) if s < 0 else (P[-2], P[-1])
        d = ((b[0] - a[0]) * s, 0, (b[2] - a[2]) * s)
        if kerb:
            pts = ring_["left"] + ring_["right"]
        else:
            pts = ring_["left0"] + ring_["right0"]
        fl = [pts[0], pts[-1], ring_["floor"][2], ring_["floor"][0]]
        vis += facing(fl, d, mat="track_under", uv=[(0, 0), (width, 0), (width, 130), (0, 130)])
        col += facing(fl, d)
        if kerb:
            for part in (ring_["left"], ring_["right"]):
                p = part[1:] if part is ring_["left"] else part[:-1]
                q = p + ([part[0]] if part is ring_["left"] else [part[-1]])
                vis += facing(q, d, mat=kerb_mat, uv=[(0, 0), (60, 0), (120, 60), (60, 120), (0, 90)][:len(q)])
    return vis, col


def build(L):
    import candy
    from shapes import arc_wall, berry, blob, cherry, dollop, facing, gumdrop, pol, shell_border
    a = L.area(2)
    ice = dict(surface="SURFACE_DEFAULT")
    L.material("sl_pink", tex="ic_pink_s", tile=500, tint=(1.12, 1.1, 1.12), **ice)
    L.material("sl_choc", tex="ic_choc_s", tile=500, tint=(1.45, 1.35, 1.3), **ice)
    L.material("sl_mint", tex="ic_mint_s", tile=500, tint=(1.15, 1.12, 1.12), **ice)
    L.material("sl_jam", tex="jam", tile=460, tint=(1.3, 1.1, 1.1), scroll=(0, -.10), **ice)
    L.material("kerb", tex="cane", tile=(420, 420), tint=(1.3, 1.25, 1.25))
    L.material("kerb_g", tex="cane_green", tile=(420, 420), tint=(1.3, 1.25, 1.25))
    for f in ("pink", "choc", "mint", "white"):
        L.material("under_" + f, tex="drip_" + f, tile=(420, 1), tint=(1.2, 1.15, 1.15))
    L.material("track_under", tex="sp_vanilla", tile=460)
    for f in ("choc", "vanilla", "pink"):
        L.material("hall_" + f, tex="sp_" + f, tile=1250, collide=False, tint=(1.1, 1.05, 1.05))
    L.material("hall_cream", tex="cream", tile=1100, collide=False, tint=(1.2, 1.15, 1.15))
    L.material("hall_jam", tex="jam", tile=1000, collide=False)
    L.material("hall_top", tex="ic_choc", tile=1200, collide=False)
    L.material("pillar", tex="cane", tile=(TAU * 1700 / 4, 2400), tint=(1.1, 1.05, 1.05))
    L.material("lake", tex="milk", tile=1200, collide=False, tint=(1.05, .72, .80), scroll=(.02, .03))
    L.material("lamp", tint=(1, .93, .62), shade=False, fog=False, collide=False)
    L.material("lamp_halo", tex=candy.halo(), layer="transparent", fit=True, shade=False, fog=False, collide=False, two_sided=True)

    L.material("sl_arrow", tex=candy.arrow(), fit=True, layer="alpha", collide=False, tint=(1.2, 1.2, 1.2))
    P, bank = stations(ROUTE, TOP_Y)
    bank = [b * min(1, max(0, len(bank) - 3 - i) / 8) for i, b in enumerate(bank)]       # level again where it meets the biscuit
    Q, qbank = chute(P)
    # the gap: everything behind it lies lower and starts a little later
    low = [(x, y - FALL, z) for x, y, z in P[JUMP:]]
    t = GAP / math.dist(low[0], low[1])
    low[0] = lerp(low[0], low[1], t)
    # The track runs on into the round biscuit with its kerbs. Where a straight edge meets a round one there would be holes left and right.
    e = side(low[-2], low[-1])
    efwd = (e[1], -e[0])
    x, y, z = low[-1]
    into = low + [(x + efwd[0] * 340, y, z + efwd[1] * 340)]
    parts = [(P[:62], bank[:62], "sl_pink", "kerb", "under_white", 0), (P[61:JUMP + 1], bank[61:JUMP + 1], "sl_choc", "kerb_g", "under_pink", 61),
             (into, bank[JUMP:] + [0.0], "sl_mint", "kerb", "under_choc", JUMP)]
    s0 = side(P[FORK - 1], P[FORK])
    inner_right = s0[0] * P[FORK][0] + s0[1] * P[FORK][2] < 0
    opened = set(range(FORK - 2, FORK + 1)) | set(range(MERGE - 1, MERGE + 2))
    kw = {"open_right" if inner_right else "open_left": opened}
    for i, (p, b, fl, kb, un, first) in enumerate(parts):
        vis, col = track(p, b, WIDTH, fl, (110, 190), kb, un, first=first, **(kw if i == 0 else {}))
        a.add(f"track{i}", vis, col=False, max_edge=1400)
        a.collision(f"track_solid{i}", col)
    vis, col = track(Q, qbank, 620, "sl_jam", (80, 84), "kerb", "under_white")
    a.add("chute", vis, col=False, max_edge=1400)
    a.collision("chute_solid", col)

    # arrows on the icing: towards the short cut, and in front of the gap
    m = Mesh()
    k = 1 if inner_right else -1
    for i, off, turn in ((FORK - 7, 60 * k, 10 * k), (FORK - 5, 170 * k, 25 * k), (FORK - 3, 290 * k, 40 * k), (JUMP - 4, 0, 0), (JUMP - 3, 0, 0), (JUMP - 2, 0, 0)):
        p, q = P[i], P[i + 1]
        (sx, sz), l = side(p, q), math.dist(p, q)
        f = (sz, (q[1] - p[1]) / l, -sx)
        r = (sx, -bank[i], sz)
        s, c = math.sin(math.radians(turn)), math.cos(math.radians(turn))
        ff, rr = tuple(f[j] * c + r[j] * s for j in range(3)), tuple(r[j] * c - f[j] * s for j in range(3))
        ctr = tuple(lerp(p, q, .5)[j] + r[j] * off + (7 if j == 1 else 0) for j in range(3))
        at = lambda u, v: tuple(ctr[j] + rr[j] * u * 170 + ff[j] * v * 170 for j in range(3))
        m += facing([at(-1, -1), at(1, -1), at(1, 1), at(-1, 1)], (0, 1, 0), mat="sl_arrow", uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    a.add("arrows", m, col=False, ao=False)

    # -- where it begins and ends
    def platform(name, at, d, r, y):
        yaw = math.degrees(math.atan2(d[0], d[1]))
        c = (at[0] + d[0] * (r - 60), at[1] + d[1] * (r - 60))
        a.add(name, prism(circle(*c, r, 20), y - 170, y, {"top": "biscuit", "side": "biscuit_side", "bottom": "biscuit_side"}), max_edge=700)
        return c, yaw
    d = side(P[0], P[1])
    fwd = (d[1], -d[0])
    top, yaw0 = platform("start_biscuit", (P[0][0], P[0][2]), (-fwd[0], -fwd[1]), 900, P[0][1] - 1)
    end, yaw1 = platform("end_biscuit", (low[-1][0], low[-1][2]), efwd, 1150, low[-1][1] - 1)
    ends = dict(top=top, top_y=P[0][1] - 1, yaw=yaw0 + 180, end=end, end_y=low[-1][1] - 1, end_yaw=yaw1, track=P[:JUMP + 1] + low, bank=bank[:JUMP + 1] + bank[JUMP:], chute=Q, fwd=fwd, efwd=efwd)

    def gate(name, c, y, face, r, frame):
        """Wall of cake with a tunnel mouth; stands on the far side of a platform and looks along face (yaw)."""
        w, h, dp = 900, 760, 260
        m = arch(w, h, dp, 300, 420, {"side": "sp_vanilla", "inner": "cream", "top": "ic_pink_s"}, 6)
        m += facing([(-160, 0, -dp / 2 + 4), (160, 0, -dp / 2 + 4), (160, 430, -dp / 2 + 4), (-160, 430, -dp / 2 + 4)], (0, 0, 1), mat="tunnel", uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
        rr = 150 + 34
        path = [(-rr, 0, dp / 2)] + [(-rr * math.cos(math.pi * i / 8), 270 + rr * math.sin(math.pi * i / 8), dp / 2) for i in range(9)] + [(rr, 0, dp / 2)]
        fr = tube(path, 34, 6, frame)
        s, k = math.sin(math.radians(face)), math.cos(math.radians(face))
        px, pz = c[0] - s * (r - 150), c[1] - k * (r - 150)
        a.add(name, m.rot_y(face).move(px, y, pz))
        a.collision(name + "_back", box(-450, 0, -dp / 2 - 60, 450, 760, -dp / 2 + 20, None).rot_y(face).move(px, y, pz))
        top_ = Mesh()
        for i, x in enumerate((-300, 0, 300)):
            top_ += dollop(x, h - 4, 0, 120, 120, "cream", 8) + berry(x, h + 90, 0, 62, i * 40)
        a.add(name + "_frame", (fr + top_).rot_y(face).move(px, y, pz), col=False)
        return px, pz
    ends["in"] = gate("gate_in", top, ends["top_y"], ends["yaw"], 900, "kerb")
    ends["out"] = gate("gate_out", end, ends["end_y"], ends["end_yaw"] + 180, 1150, "kerb")
    # fence of gumdrops round both platforms
    m = Mesh()
    for c, r, y, open_yaw, half, n in ((top, 900, ends["top_y"], ends["yaw"], 40, 22), (end, 1150, ends["end_y"], ends["end_yaw"] + 180, 32, 26)):
        for i in range(n):
            t = 360 * i / n
            off = abs((t - open_yaw + 180) % 360 - 180)
            if off < half or (off > 180 - (36 if r < 1000 else 24)):
                continue
            m += gumdrop(*pol(c[0], c[1], r - 60, t, y - 6), 62, "gum_" + "rygpo"[i % 5], 7)
    a.add("platform_gums", m)

    # -- the hollow
    n, lo, hi = 10, -7400, 8000
    bands = [(lo, -4700, "hall_choc"), (-4700, -4250, "hall_cream", 90), (-4250, -1100, "hall_vanilla"), (-1100, -760, "hall_jam", 70), (-760, 2700, "hall_pink"),
             (2700, 3120, "hall_cream", 90), (3120, hi, "hall_choc")]
    a.add("hall", arc_wall(0, 0, R_HALL, 0, 360, [(p[0], p[1], p[2]) for p in bands], n, inward=True), col=False, max_edge=2600, ao=False)
    ceil = Mesh()
    for r0, r1 in ((0, 4000), (4000, R_HALL)):
        for t0 in range(0, 360, n):
            q = [pol(0, 0, r0, t0, hi), pol(0, 0, r1, t0, hi), pol(0, 0, r1, t0 + n, hi), pol(0, 0, r0, t0 + n, hi)]
            ceil += facing(q[1:] if r0 == 0 else q, (0, -1, 0), mat="hall_top")
    a.add("hall_ceiling", ceil, col=False, max_edge=2600, ao=False)
    fl = Mesh()
    for r0, r1 in ((0, 4000), (4000, R_HALL)):
        for t0 in range(0, 360, n):
            q = [pol(0, 0, r0, t0, lo), pol(0, 0, r1, t0, lo), pol(0, 0, r1, t0 + n, lo), pol(0, 0, r0, t0 + n, lo)]
            fl += facing(q[1:] if r0 == 0 else q, (0, 1, 0), mat="lake")
    a.add("lake", fl, col=False, max_edge=2600, ao=False)
    a.add("pillar", lathe([(1450, lo), (1300, lo + 700), (1300, hi - 900), (1700, hi)], 14, "pillar"), col=False, max_edge=2400, ao=False)
    a.collision("pillar_solid", cylinder(0, lo, 0, 1320, hi - lo, 14, None, top=False, bottom=False))
    border = Mesh()
    for y0, r in ((2700, R_HALL), (-4700, R_HALL)):
        for t0 in range(0, 360, 10):
            x, y, z = pol(0, 0, r - 40, t0 + 5, y0)
            border += berry(x, y - 260, z, 230, t0) if (t0 // 10) % 3 == 0 else gumdrop(x, y - 60, z, 190, "gum_" + "rygpo"[t0 // 10 % 5], 6)
    a.add("hall_fruit", border, col=False, ao=False, max_edge=3000)
    # sugar lamps on candy canes give the light
    m, halo = Mesh(), Mesh()
    lamps = [(t, 6300 - 884 * k, 7450) for k, t in enumerate(range(20, 20 + 360 * 2, 48))]
    for k, (t, y, r) in enumerate(lamps):
        x, _, z = pol(0, 0, r, t)
        m += sphere(x, y, z, 150, 8, 5, "lamp") + cylinder(x, y + 140, z, 26, 520, 5, "cane", top=False, bottom=False)
        m += tube([(x, y + 650, z), (*lerp((x, 0, z), (0, 0, 0), -.05)[:1], y + 720, lerp((x, 0, z), (0, 0, 0), -.05)[2])], 26, 5, "cane", caps=False)
        halo += picture(x * .985, y, z * .985, 900, 900, "lamp_halo", t + 180)
        a.light(x * .93, y, z * .93, (1.0, .78, .48), 4200, .85, shadow=False)
    a.add("lamps", m, col=False, ao=False, max_edge=3000)
    a.add("lamp_halos", halo, col=False, ao=False, max_edge=3000)
    a.collision("death", quad((-8191, DEATH, 8191), (8191, DEATH, 8191), (8191, DEATH, -8191), (-8191, DEATH, -8191)), "SURFACE_DEATH_PLANE")
    a.camera("CAMERA_MODE_SLIDE_HOOT", far=20000).sky((40, 14, 12))
    place(L, a, ends)


def place(L, a, e):
    s = lambda yaw: (math.sin(math.radians(yaw)), math.cos(math.radians(yaw)))
    x, z = e["top"]
    y = e["top_y"]
    f = s(e["yaw"])
    a.obj("MODEL_NONE", "bhvAirborneWarp", (x + f[0] * 330, y + 200, z + f[1] * 330), e["yaw"], "0x000A0000", note="from the third tier")
    r = (-f[1], f[0])
    a.obj("MODEL_WOODEN_SIGNPOST", "bhvMessagePanel", (x + r[0] * 420 + f[0] * 560, y, z + r[1] * 420 + f[1] * 560), e["yaw"] + 180 + 14, "DIALOG_215 << 16")
    ox, oz = e["out"]
    a.obj("MODEL_NONE", "bhvWarp", (ox, e["end_y"], oz), 0, "0x0C0B0000", note="way out")
    T = e["track"]

    def lane(i, k, off, dy=60):
        """Point k units past ring i, off units to the right of the middle."""
        p, q = T[i], T[i + 1]
        l = math.dist(p, q)
        sx, sz = side(p, q)
        c = lerp(p, q, k / l)
        return c[0] + sx * off, c[1] + dy, c[2] + sz * off
    for i, offs in ((7, [0] * 5), (17, [-250, -120, 0, 120, 250]), (27, [250, 120, 0, -120, -250]), (45, [0] * 5), (66, [-200] * 5), (77, [200] * 5), (90, [-280, -140, 0, 140, 280]),
                    (120, [0] * 5), (133, [250, 120, 0, -120, -250]), (147, [-250, -120, 0, 120, 250]), (160, [0] * 5)):
        a.coins([lane(i + n, 0, o) for n, o in enumerate(offs)])
    q = e["chute"]
    a.coins([(p[0], p[1] + 60, p[2]) for i, p in enumerate(q) if 3 <= i < 14 and i != 9])
    p, r_ = T[JUMP], T[JUMP + 1]                                    # an arc of coins over the gap
    b = T[JUMP - 1]
    d = ((p[0] - b[0]), (p[2] - b[2]))
    l = math.hypot(*d)
    a.coins([(p[0] + d[0] / l * 210 * k, p[1] + 110 + 60 * k - 26 * k * k, p[2] + d[1] / l * 210 * k) for k in range(1, 5)])
    for i, off in BUMPERS:                                          # gumdrops off the middle, with room to pass on both sides: no pocket to get caught in
        p = T[i]
        sx, sz = side(p, T[i + 1])
        a.obj("MODEL_SSS_BUMPER", "bhvSssBumper", (p[0] + sx * off, p[1] - e["bank"][i] * off + 6, p[2] + sz * off), 36 * i, 0, note=f"bumper at ring {i}")
    ex, ez = e["end"]
    a.coin_ring((ex, e["end_y"] + 60, ez), 420, 8)
    a.obj("MODEL_STAR", "bhvStar", (ex, e["end_y"] + 250, ez), 0, "0x05000000", note="star 6")
    x, y, z = q[9]
    a.obj("MODEL_1UP", "bhv1Up", (x, y + 90, z), note="in the short cut")
