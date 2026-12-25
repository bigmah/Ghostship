"""The rides: ghost coaster, giant wheel, carousel, high striker, helter-skelter, Boo Mountain, human cannonball.
Whatever will move is a model of its own, standing in its place as an object; the rest is part of the area."""
import math

from sm64kit import *          # noqa: F401,F403

import layout as l
import props as p

WARM, BLUE, GHOST = (1.0, 0.62, 0.3), (0.45, 0.62, 1.0), (0.62, 0.5, 1.0)


def machine(k, model, behavior, pos, yaw=0, param=0, acts="ALL_ACTS", note=""):
    """One of the course's own objects; model without MODEL_MNC_, behavior without bhvMnc. Both are in levels/mnc/objects.h."""
    k.a.obj(f"MODEL_MNC_{model}" if model else "MODEL_NONE", f"bhvMnc{behavior}", pos, yaw, param, acts, note=note or behavior.lower())


def strut(a, b, r, mat, r2=None, n=4):
    """Beam between two points, without ends."""
    a, b = tuple(map(float, a)), tuple(map(float, b))
    t = norm(tuple(q - w for w, q in zip(a, b)))
    u = norm(cross(t, (0, 1, 0) if abs(t[1]) < 0.95 else (0, 0, 1)))
    v = cross(t, u)
    r2 = r if r2 is None else r2
    ring_ = lambda c, rr: [tuple(c[i] + rr * (u[i] * math.cos(w) + v[i] * math.sin(w)) for i in range(3)) for w in (TAU * (j + 0.5) / n for j in range(n))]
    p0, p1, m, ln = ring_(a, r), ring_(b, r2), Mesh(), math.dist(a, b)
    side = 2 * r * math.sin(math.pi / n)
    for j in range(n):
        q = (j + 1) % n
        m.face(p0[j], p0[q], p1[q], p1[j], mat=mat, uv=[(0, 0), (side, 0), (side, ln), (0, ln)])
    return m


# -- coaster --------------------------------------------------------------------------------------------------------------
W = 150                                              # half the width of the deck


def rail(step=4):
    """Track points from the landing side of the gap all the way round to the broken end."""
    t, n = l.TRACK_FINE, len(l.TRACK_FINE)
    first = next(i for i in range(n) if not l.in_gap(t[i]) and l.in_gap(t[i - 1]))
    idx = [(first + j) % n for j in range(n) if not l.in_gap(t[(first + j) % n])]
    return idx[::step] + ([idx[-1]] if (len(idx) - 1) % step else [])


def side_of(i):
    """Unit vector to the right of the direction of travel, on the map."""
    tx, _, tz = l.tangent(i)
    d = math.hypot(tx, tz)
    return -tz / d, tx / d


def edge(idx, off, y0, y1, mat, both=True):
    """Upright strip beside the track, seen from outside (or from both sides)."""
    m, run = Mesh(), 0.0
    for i, j in zip(idx, idx[1:]):
        a, b, sa, sb = l.TRACK_FINE[i], l.TRACK_FINE[j], side_of(i), side_of(j)
        ln = math.dist(a, b)
        n = max(1, round(ln / 360)) * 360
        q = [(a[0] + sa[0] * off, a[1], a[2] + sa[1] * off), (b[0] + sb[0] * off, b[1], b[2] + sb[1] * off)]
        lo, hi = (y0, y1) if not callable(y0) else (None, y1)
        pa, pb = [(c[0], (c[1] + lo) if lo is not None else y0(c), c[2]) for c in q]
        m.face(pa, pb, (q[1][0], q[1][1] + hi, q[1][2]), (q[0][0], q[0][1] + hi, q[0][2]), mat=mat,
               uv=[(0, 0), (n, 0), (n, 90), (0, 90)] if lo is not None else [(run, 0), (run + ln, 0), (run + ln, q[1][1] + hi - pb[1]), (run, q[0][1] + hi - pa[1])])
        run += ln
    if off < 0:
        m = m.flip()
    return m.two_sided() if both else m


def coaster(k):
    a, t = k.a, l.TRACK_FINE
    idx = rail(4)
    a.add("track", road([t[i] for i in idx], 2 * W, {"top": "track", "side": "white_wood", "bottom": "dark_wood"}, thick=50), col=False, max_edge=1200)
    c = road([t[i] for i in idx], 2 * W, {"top": 1, "side": 0, "bottom": 1}, thick=50)
    steep = lambda n_: n_ < len(idx) - 1 and 160 <= idx[n_] < 182                          # the plunge: waxed, so that nobody runs up to the signal box
    # where the track runs so low that Mario cannot stand under it he would freeze (no step may end below a ceiling under 160):
    # there it has no ceiling; the boards of track_skirt (below, clearance under 235) keep him out and push him out
    n_ = len(idx) - 1
    under = [min(q[1] - k.ground(q[0], q[2]) for q in c.faces[i * 4 + 3].pts) for i in range(n_)]
    low = [u < 175 for u in under]
    a.collision("track_solid", Mesh([Face(f.pts) for i, f in enumerate(c.faces) if f.mat and not steep(i // 4) and not (i % 4 == 3 and i // 4 < n_ and low[i // 4])]))
    a.collision("track_plunge", Mesh([Face(f.pts) for i, f in enumerate(c.faces) if f.mat and steep(i // 4) and not (i % 4 == 3 and i // 4 < n_ and low[i // 4])]), "SURFACE_VERY_SLIPPERY")
    # running lights on the lift hill, over the midway and on the last stretch before the gap
    lit = [i for i in idx if 28 <= i <= 95 or 283 <= i <= 323]
    runs, cur = [], [lit[0]]
    for i in lit[1:]:
        if i - cur[-1] <= 4:
            cur.append(i)
        else:
            runs.append(cur)
            cur = [i]
    for r in runs + [cur]:
        for off in (-W - 5, W + 5):
            a.add("track_bulbs", edge(r, off, -52, 30, "bulbs", both=False), col=False, ao=False)
    # trestle
    m, solid = Mesh(), Mesh()
    bents = []
    for i in range(0, len(t), 9):
        x, y, z = t[i]
        zone = k.land.zone(x, z).name
        g = -620 if zone == "lake" or zone.startswith("beach") else k.ground(x, z)
        if l.in_gap(t[i]) or zone == "trench" or abs(x) < 610 and z > 0 or y - 50 - g < 90 or (zone == "terrace" and y < 700):
            continue
        sx, sz = side_of(i)
        spread = 122 + 0.09 * (y - g)
        top, low = y - 50, g - 20
        ends = [((x + s * 112 * sx, top, z + s * 112 * sz), (x + s * spread * sx, low, z + s * spread * sz)) for s in (-1, 1)]
        for q, w in ends:
            m += strut(w, q, 34, "white_wood", n=3)
            solid += p.post(w[0], w[2], 38, w[1], w[1] + min(480, top - low), None)        # upright: a leaning wall counts as a floor
        m += strut((x - 175 * sx, top - 22, z - 175 * sz), (x + 175 * sx, top - 22, z + 175 * sz), 28, "dark_wood", n=3)
        lo = low + 300
        while lo < top - 160:                        # cross bracing above head height
            hi = min(top - 30, lo + 520)
            f = lambda yy: [lerp(w, q, (yy - low) / (top - low)) for q, w in ends]
            (al, ar), (bl, br) = f(lo), f(hi)
            wd = math.dist(al, ar)
            m.face(al, ar, br, bl, mat="lattice", uv=[(0, 0), (400, 0), (400, (hi - lo) / wd * 400), (0, (hi - lo) / wd * 400)])
            lo = hi
        bents.append((i, y - g))
    for (i, h0), (j, h1) in zip(bents, bents[1:]):
        if j - i != 9 or min(h0, h1) < 420:
            continue
        mid = (i + j) // 2
        band = min(430, min(h0, h1) - 300)
        for off in (-116, 116):
            m += edge([i, mid, j], off, lambda c: c[1] - 50 - band, -50, "lattice", both=False)
    a.add("trestle", m, col=False, max_edge=1400, ao=False)
    a.collision("trestle_solid", solid, "SURFACE_NO_CAM_COLLISION")
    # low stretches are boarded up
    low = [i for i in range(0, len(t), 2) if t[i][1] - 50 - k.ground(t[i][0], t[i][2]) < 235 and k.land.zone(t[i][0], t[i][2]).name in ("park", "terrace")]
    cur = low[:1]
    for i in low[1:] + [10 ** 6]:
        if i - cur[-1] <= 2:
            cur.append(i)
            continue
        if len(cur) > 1:
            for off in (-W + 8, W - 8):
                a.add("track_skirt", edge(cur[::2] + ([cur[-1]] if len(cur) % 2 == 0 else []), off, lambda c: k.ground(c[0], c[2]) - 40, -20, "skirt", both=False))
            for e in (cur[0], cur[-1]):              # ends
                x, y, z = t[e]
                sx, sz = side_of(e)
                g = k.ground(x, z) - 40
                q = quad((x - sx * 142, g, z - sz * 142), (x + sx * 142, g, z + sz * 142), (x + sx * 142, y - 45, z + sz * 142), (x - sx * 142, y - 45, z - sz * 142), "skirt")
                a.add("track_skirt", q.flip() if e == cur[-1] else q)
        cur = [i]
    # the broken ends
    for e, sgn in ((rail(4)[-1], 1), (rail(4)[0], -1)):
        x, y, z = t[e]
        tx, _, tz = l.tangent(e)
        sx, sz = side_of(e)
        s = Mesh()
        for off, ln, dy in ((-110, 150, -40), (-40, 90, 26), (30, 190, -66), (100, 70, 10)):
            s += strut((x + off * sx, y - 24, z + off * sz), (x + off * sx + sgn * tx * ln, y - 24 + dy, z + off * sz + sgn * tz * ln), 20, "planks", 9)
        a.add("splinters", s, col=False)
        for q in (-1, 1):
            k.glow(x + q * 140 * sx, y + 120, z + q * 140 * sz, "glow", (1.0, 0.4, 0.2), 700, 0.8)
            a.add("lantern", p.post(x + q * 140 * sx, z + q * 140 * sz, 10, y - 40, y + 90, "iron") + p.globe(x + q * 140 * sx, y + 115, z + q * 140 * sz, 28, 6, 4, "lamp_red"), col=False)
    # C data for the cart
    pts = ", ".join("{ %d, %d, %d }" % tuple(round(c) for c in q) for q in t)
    k.L.c(f"// The coaster's track: {len(t)} points about 100 apart, on top of the deck, a closed loop. The rails are missing between {rail(4)[-1]} and {rail(4)[0]}.\n"
          f"const Vec3s mnc_track[{len(t)}] = {{ {pts} }};\n")


def station(k):
    a, y0, y1 = k.a, l.TERRACE, 605
    x0, x1, z0, z1 = 4080, 4592, -520, 1080
    a.add("platform", box(x0, y0 - 10, z0, x1, y1, z1, {"top": "planks", "side": "red_panel"}, skip=("bottom",)), max_edge=420)
    m, solid = Mesh(), Mesh()
    for z in (-420, 120, 660, 980):
        for x in (4140, 4540):
            m += p.post(x, z, 20, y1, y1 + 430, "white_wood")
            solid += p.post(x, z, 26, y1, y1 + 430, None)
    roof = p.awning(1500, 560, y1 + 430, y1 + 600, "blue_cloth", "blue_edge", 70).rot_y(90)
    roof_solid = Mesh(roof.faces[:5])
    m += roof.move(4340, 0, 280)
    solid += roof_solid.move(4340, 0, 280)
    a.add("station", m, col=False)
    a.collision("station_solid", solid)
    # sign on the roof, towards the plaza
    a.add("station_sign", p.sign_board("sign_coaster", 760, 380, 30).rot_y(-90).move(3990, y1 + 440, 280)
          + p.post(3995, 20, 16, y1 + 300, y1 + 460, "gold") + p.post(3995, 540, 16, y1 + 300, y1 + 460, "gold"), col=False)
    for z in (-60, 640):
        a.add("lantern", p.post(4340, z, 6, y1 + 330, y1 + 440, "iron") + p.globe(4340, y1 + 310, z, 30, 6, 4, "lamp"), col=False)
        k.glow(4340, y1 + 310, z, "glow", WARM, 1000, 1.1)
    # steps up from the terrace, with a smooth slope as collision
    n, run = 7, 44
    st = stairs(0, 0, 0, 520, n, (y1 - y0) / n, run, {"top": "planks", "side": "red_panel"}).rot_y(90).move(x0 - n * run, y0, 280)
    a.add("station_steps", st, col=False)
    a.collision("station_steps_solid", ramp(0, 0, 0, 520, n * run, y1 - y0).rot_y(90).move(x0 - n * run, y0, 280))
    for z in (-60, 620):                             # handrails
        a.add("rail", p.post(x0 - n * run, z, 14, y0, y0 + 130, "gold") + p.post(x0 - 6, z, 14, y1, y1 + 130, "gold")
              + strut((x0 - n * run, y0 + 120, z), (x0 - 6, y1 + 120, z), 12, "gold"), col=False)
    for z, w in ((-300, 440), (850, 440)):           # railing along the front of the platform
        rail_(k, [(x0 + 12, y1, z - w / 2), (x0 + 12, y1, z + w / 2)], (4340, 280))
    rail_(k, [(x0 + 12, y1, z0 + 12), (x1 - 60, y1, z0 + 12)], (4340, 280))
    machine(k, "CART", "Cart", (4750, 620, 250), 180)
    plunge_gate(k)
    for i, q in enumerate((347, 353, 358, 363)):     # Boos that swoop over the cart in the tunnel, from alternating sides
        (x0, _, z0), (x, y, z), (x1, _, z1) = (l.TRACK_FINE[j] for j in (q - 1, q, q + 1))
        s, ln = 1 - 2 * (i % 2), math.dist((x0, z0), (x1, z1))
        ax, az = -s * (z1 - z0) / ln, s * (x1 - x0) / ln                                # across, towards the other side
        k.a.obj("MODEL_BOO", "bhvMncSpook", (x - 230 * ax, y + 300, z - 230 * az), math.degrees(math.atan2(ax, az)), f"{i % 2} << 16", note="spook in the tunnel")


def upright(a, b, y0, y1, towards, mat=None):
    """Wall over the ground line a-b whose front looks at the point `towards`, all (x, z). y0, y1: numbers or one per end."""
    (a0, b0), (a1, b1) = (y if isinstance(y, tuple) else (y, y) for y in (y0, y1))
    m = Mesh().face((a[0], a0, a[1]), (b[0], b0, b[1]), (b[0], b1, b[1]), (a[0], a1, a[1]), mat=mat)
    nx, _, nz = polygon_normal(m.faces[0].pts)
    return m if nx * (towards[0] - a[0]) + nz * (towards[1] - a[1]) > 0 else m.flip()


def rail_(k, path, inside, h=110, mat="gold", posts=340):
    """Handrail: posts, two bars. It holds whoever comes from the side of `inside`, a point (x, z) of the walkway, and lets in who comes from
    outside. Never both sides at once: a thin wall that faces both ways throws Mario through."""
    m = Mesh()
    for a, b in zip(path, path[1:]):
        n = max(1, round(math.dist(a, b) / posts))
        for i in range(n + (1 if b == path[-1] else 0)):
            q = lerp(a, b, i / n)
            m += p.post(q[0], q[2], 11, q[1] - 6, q[1] + h, mat, 3)
        for dy in (h - 6, h * 0.5):
            m += strut((a[0], a[1] + dy, a[2]), (b[0], b[1] + dy, b[2]), 8, mat, n=3)
    k.a.add("railing", m, col=False)
    c = Mesh()
    for a, b in zip(path, path[1:]):
        c += upright((a[0], a[2]), (b[0], b[2]), (a[1] - 5, b[1] - 5), (a[1] + h, b[1] + h), inside)
    k.a.collision("railing_solid", c, "SURFACE_NO_CAM_COLLISION")


def cart_mesh():
    """Ghost cart: runs towards -z with yaw 180, so its nose is at +z in the model. Origin on the deck."""
    b = Mesh()
    low, high, zb, zf = 26, 150, -150, 62
    for s in (-1, 1):                                # painted sides, leaning out
        q = [(s * 94, low, zb), (s * 94, low, zf), (s * 108, high, zf), (s * 108, high, zb)]
        b.face(*q[::-s], mat="cart_side", uv=[(0, 0), (1, 0), (1, 1), (0, 1)][::-s])
        b.face(*[(s * 109, high, zb - 4), (s * 109, high, zf), (s * 86, high, zf - 14), (s * 86, high, zb + 12)][::s], mat="gold")
        b.face(*[(s * 86, 88, zb + 12), (s * 86, 88, zf - 14), (s * 86, high, zf - 14), (s * 86, high, zb + 12)][::-s], mat="red_paint")
    b.face((94, low, zb), (-94, low, zb), (-108, high, zb), (108, high, zb), mat="cart_paint")
    b += picture(0, 101, zb - 3, 186, 146, "cart_back", 180)                               # rear, with the number
    b += box(-86, 84, zb + 10, 86, 88, zf - 14, "red_paint", skip=("bottom",))               # floor inside
    b += box(-92, 88, zb, 92, 182, zb + 32, {"side": "red_panel", "top": "gold"}, skip=("bottom",)) + box(-86, 88, zb + 30, 86, 106, zb + 66, "red_paint", skip=("bottom", "back"))
    b.face((-86, high, zf - 14), (86, high, zf - 14), (86, 88, zf - 14), (-86, 88, zf - 14), mat="red_paint")
    b.face((108, high, zf - 14), (108, high, zf), (-108, high, zf), (-108, high, zf - 14), mat="gold")
    b += box(-116, 18, zb - 18, 116, 36, zf + 60, {"side": "gold", "top": "gold", "bottom": "iron"})   # bumper all round
    # the boo that pulls it: head, brows, eyes, mouth, arms on the sides
    b += sphere(0, 0, 0, 114, 12, 7, "ghost", ry=108).scale(1, 1, 0.68).move(0, 136, 104)
    for s in (-1, 1):
        b += picture(s * 41, 168, 180, 46, 62, "ghost_eye", s * 14, -14)
        b += tube([(s * 92, 124, 96), (s * 122, 132, 122), (s * 126, 118, 158)], 19, 6, "ghost", scales=[1.1, 1.0, 0.5])
        b += p.globe(s * 80, 62, zb - 12, 20, 8, 5, "lamp_red", hi=90)
        b += p.globe(s * 98, 194, zb + 16, 16, 6, 4, "lamp_blue") + p.post(s * 98, zb + 16, 6, 150, 184, "gold", 3)
        for z in (-98, 48):
            b += cylinder(0, 0, 0, 36, 18, 10, {"side": "iron", "top": "iron", "bottom": "iron"}).rot_z(90).move(s * 106 + 9, 34, z)
            b += picture(0, 0, 0, 66, 66, "hub", 90 * s).move(s * 117, 34, z)
    b += sphere(0, 112, 146, 46, 10, 5, "black", ry=28) + box(-34, 122, 184, 34, 134, 193, "cream_paint")
    b += sphere(0, 98, 172, 22, 6, 4, "red_paint", ry=12)
    return b


def cart(L):
    m = L.model("cart", cull=500)
    m.add("cart", cart_mesh(), col=False)
    m.light(0, 420, 420, (1.0, 0.9, 0.8), 1000, 1.5, shadow=False)
    m.light(0, 260, -420, WARM, 700, 1.2, shadow=False)
    m.collision("cart_solid", box(-108, 0, -155, 108, 88, 155) + box(-108, 88, -155, 108, 176, -118, skip=("bottom",)) + box(-108, 88, 46, 108, 170, 155, skip=("bottom",))
                + box(-108, 88, -118, -86, 150, 46, skip=("bottom",)) + box(86, 88, -118, 108, 150, 46, skip=("bottom",)))


def plunge_gate(k):
    """A boom at the top of the plunge: up for the cart, down for whoever tries to climb it from below."""
    m = k.L.model("gate", cull=500)                   # origin at its hinge, 190 left of the track; the boom reaches along +x
    g = box(-10, 60, -13, 372, 92, 13, "stripes_warn") + box(-10, 250, -13, 372, 282, 13, "stripes_warn")
    for x in (40, 180, 320):
        g += box(x - 9, 92, -9, x + 9, 250, 9, "cream_paint", skip=("top", "bottom"))
    g += picture(180, 172, -14, 150, 150, "sign_noentry", 180) + picture(180, 172, 14, 150, 150, "sign_noentry") + box(-60, 40, -30, -10, 300, 30, "iron")
    m.add("boom", g, col=False)
    m.collision("boom_solid", box(-20, -60, -30, 390, 470, 30))
    i = 163
    x, y, z = l.TRACK_FINE[i]
    (sx, sz), (tx, _, tz) = side_of(i), l.tangent(i)
    hx, hz = x - 185 * sx, z - 185 * sz               # +x of the model runs to the right of the track
    machine(k, "GATE", "Gate", (hx, y, hz), math.degrees(math.atan2(-sz, sx)), f"{i} << 16", note="boom at the top of the plunge")
    k.a.add("gate_posts", p.post(hx, hz, 24, y - 60, y + 330, "iron", 5) + p.post(x + 205 * sx, z + 205 * sz, 24, y - 60, y + 260, "iron", 5) + p.globe(hx, y + 352, hz, 30, 6, 4, "lamp_red"), col=False)
    k.glow(hx, y + 352, hz, "glow_red", (1.0, 0.4, 0.2), 600, 0.8)


def signal_box(k):
    """Platform over the lake beside the landing side of the gap: the coaster star."""
    x, y, z = l.SIGNAL
    m = box(x - 240, y - 40, z - 240, x + 240, y, z + 240, {"top": "planks", "side": "white_wood", "bottom": "dark_wood"})
    k.a.add("signal_deck", m)
    legs, s = Mesh(), Mesh()
    for dx in (-190, 190):
        for dz in (-190, 190):
            legs += strut((x + dx * 1.35, -620, z + dz * 1.35), (x + dx, y - 40, z + dz), 32, "white_wood")
            s += p.post(x + dx * 1.25, z + dz * 1.25, 40, -620, 200, None)
    for lo in (60, 540, 1020):
        for q in range(4):
            c = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
            (ax, az), (bx, bz) = c[q], c[(q + 1) % 4]
            f = lambda yy: 190 * (1.35 - 0.35 * (yy + 620) / (y + 580))
            r0, r1 = f(lo), f(lo + 400)
            legs.face((x + ax * r0, lo, z + az * r0), (x + bx * r0, lo, z + bz * r0), (x + bx * r1, lo + 400, z + bz * r1), (x + ax * r1, lo + 400, z + az * r1),
                      mat="lattice", uv=[(0, 0), (400, 0), (400, 400), (0, 400)])
    k.a.add("signal_legs", legs, col=False, ao=False, max_edge=1400)
    k.a.collision("signal_legs_solid", s, "SURFACE_NO_CAM_COLLISION")
    hut = box(-90, 0, -90, 90, 230, 90, "green_panel", skip=("bottom",)) + picture(0, 150, 92, 100, 100, "window") + picture(0, 150, -92, 100, 100, "window", 180)
    hut += lathe([(190, 215), (10, 340)], 4, "red_paint", smooth=False, start=45) + lathe([(120, 217), (190, 215)], 4, "dark_wood", smooth=False, start=45)
    k.a.add("signal_hut", hut.move(x - 140, y, z + 140))
    mast = p.post(x + 200, z - 200, 14, y, y + 420, "iron") + p.globe(x + 200, y + 440, z - 200, 34, 6, 4, "lamp_red")
    k.a.add("signal_mast", mast, col=False)
    k.glow(x + 200, y + 440, z - 200, "glow", (1.0, 0.5, 0.25), 900, 1.2)
    rail_(k, [(x - 228, y, z - 228), (x - 228, y, z + 228), (x + 228, y, z + 228), (x + 228, y, z - 60)], (x, z))


# -- giant wheel ----------------------------------------------------------------------------------------------------------
def wheel_model(L):
    m = L.model("wheel", cull=2000)
    R, half = l.WHEEL_R, 275
    side = Mesh()
    n = 24
    ringpt = lambda r, i: (r * math.sin(TAU * i / n), r * math.cos(TAU * i / n))
    for i in range(n):                               # rim: bulbs outside, truss inside; seen from the front, one side of the wheel
        for r0, r1, mat, per, h in ((1395, 1480, "bulbs", 360, 90), (1225, 1395, "truss", 300, 130)):
            (ax, ay), (bx, by), (cx, cy), (dx, dy) = ringpt(r0, i + 1), ringpt(r0, i), ringpt(r1, i), ringpt(r1, i + 1)
            u = per if r0 > 1300 else per * 1.0
            side.face((ax, ay, half), (bx, by, half), (cx, cy, half), (dx, dy, half), mat=mat, uv=[(u, 0), (0, 0), (0, h), (u, h)])
        (ax, ay), (bx, by) = ringpt(1395, i), ringpt(1395, i + 1)
        (cx, cy), (dx, dy) = ringpt(1480, i), ringpt(1480, i + 1)
        side.face((dx, dy, half - 26), (cx, cy, half - 26), (ax, ay, half - 26), (bx, by, half - 26), mat="red_paint")     # back of the bulbs' board
    for i in range(8):
        a = TAU * i / 8
        arm = box(-26, 120, half - 40, 26, 1400, half - 4, "cream_paint", skip=("top", "bottom"))
        q = Mesh().face((-34, 330, half + 1), (34, 330, half + 1), (34, 1230, half + 1), (-34, 1230, half + 1), mat="bulbs_blue" if i % 2 else "bulbs",
                        uv=[(0, 0), (0, 90), (900, 90), (900, 0)][::1])
        side += (arm + q).rot_z(-math.degrees(a))
        b = a + TAU / 16                             # thin stays between the spokes
        side += strut((180 * math.sin(a), 180 * math.cos(a), half - 20), (1240 * math.sin(b), 1240 * math.cos(b), half - 20), 9, "gold", n=3)
        c = a - TAU / 16
        side += strut((180 * math.sin(a), 180 * math.cos(a), half - 20), (1240 * math.sin(c), 1240 * math.cos(c), half - 20), 9, "gold", n=3)
    side += p.star_solid(330, 60, "lamp", "gold").move(0, 0, half + 60)
    disc_ = lathe([(170, 0), (170, half + 40), (0, half + 40)], 12, ["gold", "red_paint"]).rot_x(90)
    side += disc_
    side += lathe([(330, half + 6), (240, half + 10)], 12, "bulbs").rot_x(90)
    whole = side + side.copy().rot_y(180)
    for i in range(16):
        a = TAU * i / 16
        x, y = R * math.sin(a), R * math.cos(a)
        whole += strut((x, y, -half), (x, y, half), 24 if i % 2 == 0 else 14, "gold" if i % 2 == 0 else "iron", n=5 if i % 2 == 0 else 3)
    m.add("wheel", whole, col=False, ao=False, max_edge=1300)


def gondola_model(L, name, cloth, paint):
    """Hangs from the origin, its floor l.HANG below. The parasol is only cloth: whoever jumps doesn't hit his head."""
    m = L.model(name, cull=700)
    f, r = -l.HANG, 175
    up = 58                                           # the axle runs through the cloth, so that there is a wide view below its edge
    g = lathe([(r, up - 104), (90, up - 40), (16, up + 24)], 8, cloth, smooth=False, start=22.5) + lathe([(20, up - 100), (r, up - 104)], 8, "dark_wood", smooth=False, start=22.5)
    g += sphere(0, up + 36, 0, 20, 6, 4, "gold")
    pts = circle(0, 0, r, 8, start=math.pi / 8)
    for a, b in zip(pts, pts[1:] + pts[:1]):
        g.face((a[0], up - 158, a[1]), (b[0], up - 158, b[1]), (b[0], up - 100, b[1]), (a[0], up - 100, a[1]), mat=cloth.replace("cloth", "edge"), uv=[(0, 5), (200, 5), (200, 150), (0, 150)])
    for x, z in circle(0, 0, 140, 4, start=math.pi / 4):
        g += p.post(x, z, 11, f, up - 100, "gold")
    g += disc(0, f, 0, 200, 8, "planks").rot_y(22.5)
    g += lathe([(200, f), (200, f + 22), (224, f + 22), (224, f - 12), (150, f - 72), (0, f - 86)][::-1], 8, [paint, paint, "gold", "gold", "gold"], smooth=False, start=22.5)
    g += p.globe(0, up - 134, 0, 26, 8, 5, "lamp") + p.post(0, 0, 14, up - 112, up + 30, "iron")
    m.add("gondola", g, col=False)
    m.light(0, up - 150, 0, WARM, 520, 1.3)
    # a little deeper than it looks: at the bottom it pushes away whoever stands in its way instead of flattening him
    m.collision("floor", lathe([(224, f - 112), (224, f), (0, f)], 8, None, smooth=False, start=22.5) + disc(0, f - 112, 0, 224, 8).flip().rot_y(22.5))


def wheel(k):
    wheel_model(k.L)
    gondola_model(k.L, "gondola", "red_cloth", "blue_panel")
    gondola_model(k.L, "gondola_blue", "blue_cloth", "red_panel")
    x, y, z = l.WHEEL
    machine(k, "WHEEL", "Wheel", (x, y, z), note="giant wheel, makes its gondolas")
    m, solid = Mesh(), Mesh()
    for s in (-1, 1):                                # two A-frames
        zz = z + s * 450
        for q in (-1, 1):
            foot, head = (x + q * 1150, 130, zz + s * 60), (x, y, zz)
            m += strut(foot, head, 62, "blue_paint", 44)
            solid += cbox(x + q * 1090, 130, zz + s * 56, 150, 420, 110, skip=("bottom",))
            m += cbox(foot[0], 120, foot[2], 240, 90, 240, "blocks", skip=("bottom",))
            k.a.collision("foot", cbox(foot[0], 120, foot[2], 240, 90, 240, skip=("bottom",)))
        f = lambda t_, q: lerp((x + q * 1150, 130, zz + s * 60), (x, y, zz), t_)
        for t_ in (0.42, 0.7):
            m += strut(f(t_, -1), f(t_, 1), 26, "blue_paint")
        m += strut(f(0.42, -1), f(0.7, 1), 14, "gold", n=3) + strut(f(0.42, 1), f(0.7, -1), 14, "gold", n=3)
        m += (cylinder(0, 0, 0, 110, 60, 10, "gold").rot_x(90 * s)).move(x, y, zz - s * 40)
    k.a.add("wheel_frame", m, col=False, max_edge=1200)
    k.a.collision("wheel_frame_solid", solid, "SURFACE_NO_CAM_COLLISION")
    # boarding stage on the south side: its edge is level with a gondola's floor at the bottom
    top = l.BOARDING
    x0, x1, z0, z1 = -430, 430, z + 250, z + 600
    k.a.add("stage", box(x0, 130, z0, x1, top, z1, {"top": "planks", "side": "blue_panel"}, skip=("bottom",)))
    k.a.add("stage_ramp", ramp(0, 150, z1 + 330, 620, 330, top - 150, {"top": "planks", "side": "planks_up"}, 180))
    k.a.add("stage_bulbs", p.ribbon([(x0, 0), (x1, 0)], 60, 0).move(0, top - 70, z1 + 4), col=False)
    for s in (-1, 1):
        rail_(k, [(s * 418, top, z0 + 20), (s * 418, top, z1 - 12), (s * 320, top, z1 - 12)], (0, (z0 + z1) / 2))
        k.a.add("gate_post", p.post(s * 330, z1 + 40, 22, 130, 880, "gold") + p.globe(s * 330, 900, z1 + 40, 36, 6, 4, "lamp"), col=False)
        k.a.collision("gate_post_solid", p.post(s * 330, z1 + 40, 28, 130, 880, None))
        k.glow(s * 330, 900, z1 + 40, "glow", WARM, 1000, 1.0)
    k.a.add("wheel_sign", p.sign_board("sign_wheel", 560, 230).move(0, 640, z1 + 52), col=False)
    k.pool(0, z1 + 480, 620)
    k.glow(x, y, z + 420, "glow_big", WARM, 2400, 0.5)


# -- carousel ------------------------------------------------------------------------------------------------------------
def horse_model(L, name="horse", paint="cream_paint", cloth="red_paint", saddle="saddle_star", mane="red_paint"):
    """On its pole, in mid-gallop; origin on the deck."""
    m = L.model(name, cull=700)
    h = p.post(0, 0, 11, 0, 640, "gold", 6) + sphere(0, 6, 0, 20, 6, 3, "gold")
    # body: chest deeper than the belly, a round croup
    h += tube([(0, 196, -108), (0, 204, -78), (0, 196, -20), (0, 188, 34), (0, 200, 76), (0, 226, 100)], 50, 9, paint, scales=[0.35, 0.92, 0.94, 1.02, 0.96, 0.66], caps=True)
    h += tube([(0, 206, 78), (0, 262, 112), (0, 314, 122), (0, 334, 122)], 33, 8, paint, scales=[1.25, 0.95, 0.78, 0.4], caps=True)
    h += tube([(0, 334, 112), (0, 322, 142), (0, 292, 178), (0, 274, 196), (0, 270, 204)], 26, 8, paint, scales=[0.85, 1.08, 0.80, 0.78, 0.45], caps=True)
    for s in (-1, 1):
        h += cone(0, 0, 0, 10, 38, 4, paint, bottom=False).rot_z(-s * 12).move(s * 15, 344, 112)
        h += picture(s * 26, 320, 150, 26, 26, "horse_eye", 78 * s)
        # legs: two joints and a gold hoof; the pairs reach forwards and backwards
        for hip, knee, foot in (((s * 25, 176, 70), (s * 29, 122, 128 if s > 0 else 108), (s * 29, 74, 98 if s > 0 else 142)), ((s * 27, 184, -74), (s * 31, 118, -104 if s > 0 else -122), (s * 31, 66, -148 if s > 0 else -176))):
            h += strut(hip, knee, 24, paint, 14, 6) + strut(knee, foot, 14, paint, 11, 6) + sphere(*knee, 15, 6, 4, paint)
            t = norm(tuple(b - a for a, b in zip(knee, foot)))
            h += strut(foot, tuple(c + 24 * d for c, d in zip(foot, t)), 13, "gold", 19, 6)
    # mane in five locks, a flowing tail
    for i in range(5):
        y, z = ((348, 112), (326, 84), (296, 78), (264, 62), (232, 40))[i]
        h += tube([(0, y, z + 14), (0, y + 8, z - 10), (0, y - 30, z - 26)], 15, 5, mane, scales=[1.0, 1.15, 0.15], caps=False)
    h += tube([(0, 206, -100), (0, 226, -138), (0, 190, -176), (0, 128, -178), (0, 92, -204)], 19, 6, mane, scales=[0.7, 1.15, 1.35, 1.0, 0.1], caps=False)
    # cloth with fringe over the back, saddle, girth, bridle
    arch_ = [(-53, 158), (-51, 206), (-34, 240), (0, 252), (34, 240), (51, 206), (53, 158)]
    for (xa, ya), (xb, yb) in zip(arch_[3:], arch_[4:]):
        for s in (1, -1):
            v0, v1 = (ya - 158) / 94, (yb - 158) / 94
            q = [(s * xa, ya, 46), (s * xb, yb, 46), (s * xb, yb, -52), (s * xa, ya, -52)]
            h.face(*(q if s > 0 else q[::-1]), mat=saddle, uv=[(0, v0), (0, v1), (1, v1), (1, v0)][::1 if s > 0 else -1])
    h += sphere(0, 250, -4, 27, 8, 4, "red_paint", ry=15).scale(1, 1, 1.45) + strut((0, 246, -44), (0, 278, -54), 20, "gold", 9, 6) + strut((0, 250, 34), (0, 282, 32), 8, "gold", 5, 5)
    for a, b in (((25, 330, 134), (24, 300, 176)), ((24, 300, 176), (30, 262, 116))):
        for s in (-1, 1):
            h += strut((s * a[0], a[1], a[2]), (s * b[0], b[1], b[2]), 4, "gold", n=3)
    m.add("horse", h, col=False)
    m.collision("saddle", box(-56, 60, -84, 56, 246, 84))


def carousel(k):
    m = k.L.model("carousel", cull=1300)
    n, r = 16, 820
    c = cylinder(0, 0, 0, r, 45, n, {"top": "planks", "side": "gold"}, bottom=False, smooth=False)
    deck_solid = cylinder(0, 0, 0, r, 45, n, None, bottom=False)
    col = lathe([(250, 45), (250, 110), (215, 125), (215, 640), (260, 690)], 8, ["gold", "gold", "red_panel", "gold"], smooth=False, start=22.5)
    for i in range(8):
        col += picture(0, 380, 215 * math.cos(math.pi / 8) + 3, 150, 400, "carousel_panel").rot_y(45 * i)
    c += col
    c += lathe([(250, 700), (870, 660)], n, "red_cloth", smooth=False)                               # ceiling
    c += lathe([(870, 660), (870, 800)], n, "gold", smooth=False)
    for i in range(n):
        w = 2 * 870 * math.sin(math.pi / n)
        c += picture(0, 730, 870 * math.cos(math.pi / n) + 4, w * 0.92, 124, "carousel_panel").rot_y(360 / n * (i + 0.5))
    c += p.band(0, 0, 880, 610, 672, n) + p.band(0, 0, 880, 794, 852, n)
    c += lathe([(880, 840), (440, 980), (60, 1210)], n, "red_cloth", smooth=False) + lathe([(60, 1200), (74, 1240), (30, 1300)], 8, "gold")
    c += p.globe(0, 1330, 0, 46, 8, 5, "lamp") + p.flag(1370, 200)
    m.add("carousel", c, col=False)
    for i in range(6):
        m.light(560 * math.sin(TAU * i / 6), 560, 560 * math.cos(TAU * i / 6), WARM, 760, 0.9, shadow=False)
    m.collision("deck", deck_solid + lathe([(250, 45), (215, 120), (215, 700)], 8, None, smooth=False, start=22.5))
    m.collision("canopy", lathe([(250, 690), (870, 660), (870, 852), (440, 980), (0, 1240)], n, None, smooth=False))
    x, z = l.CAROUSEL
    y = 150
    k.a.add("carousel_kerb", lathe([(890, 120), (890, y + 12), (820, y + 12)], 24, "kerb", x, z, smooth=False), max_edge=420)
    machine(k, "CAROUSEL", "Carousel", (x, y + 14, z), note="carousel, makes its horses")
    horse_model(k.L)
    horse_model(k.L, "horse_dark", "horse_dark", "gold_paint", "saddle_moon", "gold_paint")
    k.glow(x, y + 1345, z, "glow_big", WARM, 1700, 0.5)
    for i in range(6):
        a = TAU * i / 6
        k.a.light(x + 620 * math.sin(a), y + 560, z + 620 * math.cos(a), WARM, 1000, 0.5, shadow=False)
    k.pool(x, z, 1500)


# -- high striker ---------------------------------------------------------------------------------------------------------
def striker(k):
    x, z = l.STRIKER
    y, yaw = k.ground(x, z), l.STRIKER_YAW
    place = lambda m: m.rot_y(yaw).move(x, y, z)
    h = 1450
    m = box(-130, 0, -60, 130, h, 20, {"side": "red_panel", "top": "gold"}, skip=("bottom",))
    m += Mesh().face((-60, 200, 24), (60, 200, 24), (60, h - 60, 24), (-60, h - 60, 24), mat="scale", uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    for s in (-1, 1):
        m += Mesh().face((s * 96 - 34, 190, 22), (s * 96 + 34, 190, 22), (s * 96 + 34, h - 40, 22), (s * 96 - 34, h - 40, 22), mat="bulbs",
                         uv=[(0, 0), (0, 90), (round((h - 230) / 360) * 360, 90), (round((h - 230) / 360) * 360, 0)])
        m += strut((s * 330, 0, -210), (s * 90, 820, -50), 24, "gold")
    m += p.slab([(-230, h - 30), (230, h - 30), (270, h + 190), (140, h + 330), (-140, h + 330), (-270, h + 190)], -50, 0, "star_cloth", "gold", "red_panel")
    m += picture(0, h + 140, 6, 420, 210, "sign_striker") + p.star_solid(70, 30).move(0, h + 370, -20)
    k.a.add("striker", place(m), col=False)
    k.a.collision("striker_solid", place(box(-130, 0, -60, 130, h + 300, 20, skip=("bottom",))))
    k.a.add("striker_base", place(cylinder(0, 0, 230, 330, 22, 12, {"top": "planks", "side": "gold"}, bottom=False, smooth=False)))
    on = lambda dx, dy, dz: (x + dx * math.cos(math.radians(yaw)) + dz * math.sin(math.radians(yaw)), y + dy, z - dx * math.sin(math.radians(yaw)) + dz * math.cos(math.radians(yaw)))
    # puck, bell and pad are objects
    pk = k.L.model("puck", cull=300)
    pk.add("puck", cbox(0, -26, 0, 110, 52, 40, "gold") + picture(0, 0, 21, 100, 44, "lamp_red"), col=False)
    bl = k.L.model("bell", cull=300)
    bl.add("bell", lathe([(96, -80), (76, -50), (58, 10), (30, 44), (0, 50)], 10, "bell") + lathe([(0, -70), (96, -80)], 10, "dark_wood") + sphere(0, -88, 0, 20, 6, 4, "iron") + sphere(0, 58, 0, 14, 5, 4, "iron"))
    pad = k.L.model("pad", cull=400)
    pad.add("pad", lathe([(170, 0), (150, 46), (0, 46)], 12, ["red_paint", "red_paint"]) + picture(0, 48, 0, 190, 190, "pad_star", 0, -90), col=False)
    pad.collision("pad_solid", cylinder(0, 0, 0, 162, 46, 10, None, bottom=False))
    machine(k, "PAD", "StrikerPad", on(0, 22, 250), yaw, "2 << 24", note="high striker, makes puck and bell")          # games.c counts on 22 and 250
    # diving tower beside the pad: four boards, the highest ends where the pad begins
    tower, solid = Mesh(), Mesh()
    cx, cz = 420, 260                                # in the striker's own axes, to its right
    boards = [((cx - 30, 240, cz + 200), 200, 240), ((cx + 210, 440, cz + 10), 230, 320), ((cx - 40, 660, cz - 200), 300, 200), ((cx - 120, 890, cz), 330, 200)]
    for (bx, by, bz), w, d in boards:
        b = cbox(bx, by - 24, bz, w, 24, d, {"top": "planks", "side": "gold", "bottom": "dark_wood"})
        tower += b
        solid += cbox(bx, by - 24, bz, w, 24, d)
    for dx in (-90, 90):
        for dz in (-90, 90):
            tower += p.post(cx + dx, cz + dz, 16, 0, 1200, "white_wood")
            solid += p.post(cx + dx, cz + dz, 20, 0, 1200, None)
    for dz in (-90, 90):
        tower += strut((cx + 90, 330, cz + dz), (cx + 270, 420, cz + dz), 14, "white_wood")
    for i in range(4):
        tower += Mesh().face((-90, 270, 90), (90, 270, 90), (90, 640, 90), (-90, 640, 90), mat="lattice", uv=[(0, 0), (300, 0), (300, 600), (0, 600)]).rot_y(90 * i).move(cx, 0, cz)
    tower += p.band(cx, cz, 128, 1180, 1240, 4, start=45) + cone(cx, 1240, cz, 150, 160, 4, "red_cloth", smooth=False).rot_y(0)
    k.a.add("diving_tower", place(tower), col=False)
    k.a.collision("diving_tower_solid", place(solid))
    k.a.collision("diving_cap_solid", place(cylinder(cx, 1180, cz, 135, 60, 4, None)))
    bx, by, bz = on(cx + 170, 0, cz + 330)
    k.a.add("crates", (p.crate(190) + p.crate(130).rot_y(20).move(-10, 190, 10) + p.crate(150).rot_y(35).move(190, 0, 30)).rot_y(yaw).move(bx, by, bz))
    k.glow(*on(0, h + 370, 40), "glow_big", WARM, 1500, 0.8)
    k.a.light(*on(0, 620, 420), WARM, 1100, 0.9)
    qx, _, qz = on(0, 0, 260)
    k.pool(qx, qz, 560)


# -- helter-skelter --------------------------------------------------------------------------------------------------------
def helter(k):
    x, z = l.HELTER
    y, top = k.ground(x, z), l.HELTER_TOP
    a = k.a
    a.add("helter_tower", lathe([(470, y - 20), (400, top)], 16, "barber", x, z), col=False, max_edge=1100)
    a.collision("helter_tower_solid", lathe([(466, y - 20), (466, top - 40)], 16, None, x, z))
    a.add("helter_base", lathe([(500, y - 20), (500, y + 60), (470, y + 70)], 16, ["red_panel", "gold"], x, z, smooth=False), col=False)
    # slide: one and a half turns, down to the west side
    n = 36
    r = 660
    pts = []
    for i in range(n + 1):
        t = i / n
        ang = math.radians(l.SLIDE_FROM) + TAU * 1.5 * t
        h = lerp(top - 4, y + 34, t ** 0.94 if t < 1 else 1)
        pts.append((x + r * math.sin(ang), h, z + r * math.cos(ang)))
    tx, tz = pts[-1][0] - pts[-2][0], pts[-1][2] - pts[-2][2]
    d = math.hypot(tx, tz)
    k.slide = list(pts)
    pts += [(pts[-1][0] + tx / d * 260, y + 26, pts[-1][2] + tz / d * 260)]
    c = road(pts, 330, {"top": 1, "side": 2, "bottom": 3, "wall": 4}, thick=36, walls=70, wall_thick=24)
    quads = c.faces[:len(c.faces) // 8 * 8]
    # where nobody fits under it any more the slide stands on a boarded-up foot, or Mario would get stuck in the wedge
    foot = next(i for i, q in enumerate(pts) if i > n // 2 and q[1] - 36 - k.ground(q[0], q[2]) < 330)          # 330: the tower's plinth is 150 high
    a.collision("slide_solid", Mesh([Face(f.pts) for i, f in enumerate(quads) if i % 8 == 3]), "SURFACE_VERY_SLIPPERY")
    a.collision("slide_walls", Mesh([Face(f.pts) for i, f in enumerate(quads) if i % 8 in ((2, 4) if i // 8 >= foot else (0, 2, 4, 6, 7))]))
    boards, solid, cap = Mesh(), Mesh(), Mesh()
    side = lambda i, s: [(p[0], p[2]) for p in (quads[i * 8 + (0 if s < 0 else 6)].pts[3], quads[i * 8 + (0 if s < 0 else 6)].pts[2])]      # its two lower corners
    to_tower = lambda q: (x + (q[0] - x) / math.dist(q, (x, z)) * 440, z + (q[1] - z) / math.dist(q, (x, z)) * 440)
    inner = min((-1, 1), key=lambda s: math.dist(side(foot, s)[0], (x, z)))
    for i in range(foot, len(pts) - 1):
        (y0_, y1_), mid = (pts[i][1], pts[i + 1][1]), lerp(pts[i], pts[i + 1], 0.5)
        u, w = side(i, -inner)
        out, low = (u[0] + w[0] - mid[0], u[1] + w[1] - mid[2]), (k.ground(*u) - 30, k.ground(*w) - 30)
        solid += upright(u, w, low, (y0_ + 70, y1_ + 70), out)
        boards += upright(u, w, low, (y0_ - 30, y1_ - 30), out, "red_panel")
        u, w = side(i, inner)                        # towards the tower the gap is boarded over, sloping to the slide
        tu, tw = to_tower(u), to_tower(w)
        q = [(u[0], y0_ + 66, u[1]), (w[0], y1_ + 66, w[1]), (tw[0], y1_ + 170, tw[1]), (tu[0], y0_ + 170, tu[1])]
        cap.face(*(q if polygon_normal(q)[1] > 0 else q[::-1]), mat="red_panel")
    # closed at both ends: under the slide up to its underside only, beside it up to the cap
    y_in, y_out, inner_in, inner_out = pts[foot][1], pts[-1][1], side(foot, inner)[0], side(len(pts) - 2, inner)[1]
    ends = ((side(foot, -inner)[0], inner_in, pts[foot - 1][::2], (y_in - 34, y_in - 34)),
            (inner_in, to_tower(inner_in), pts[foot - 1][::2], (y_in + 66, y_in + 170)),
            (inner_out, to_tower(inner_out), (pts[-1][0], pts[-1][2] + 900), (y_out + 66, y_out + 170)))
    for u, w, front, tops in ends:
        low = min(k.ground(*u), k.ground(*w)) - 30
        solid += upright(u, w, low, tops, front)
        boards += upright(u, w, low, tops, front, "red_panel")
    a.collision("slide_foot_cap", Mesh([Face(q.pts) for q in cap.faces]), "SURFACE_VERY_SLIPPERY")
    boards += cap
    a.collision("slide_foot_solid", solid)
    a.add("slide_foot", boards, col=False)
    a.add("slide", road(pts, 330, {"top": "slide", "side": "red_paint", "bottom": "dark_wood", "wall": "slide_wall"}, thick=36, walls=70, wall_thick=24), col=False, max_edge=1000)
    m = Mesh()
    for i in range(2, n - 4, 3):                      # brackets
        q = pts[i]
        ux, uz = (q[0] - x) / r, (q[2] - z) / r
        m += strut((x + ux * 430, q[1] - 200, z + uz * 430), (q[0] + ux * 60, q[1] - 40, q[2] + uz * 60), 16, "dark_wood", n=3)
    for i in range(0, n - 2, 4):                      # lamps on the outer edge
        q = pts[i]
        ux, uz = (q[0] - x) / r, (q[2] - z) / r
        m += p.globe(q[0] + ux * 155, q[1] + 88, q[2] + uz * 155, 24, 4, 3, "lamp")
        if i % 8 == 0:
            k.glow(q[0] + ux * 155, q[1] + 88, q[2] + uz * 155, "glow", WARM, 700, 0.7)
    # balcony: three quarters of a ring, open where the slide begins
    seg = 18
    arc0 = l.SLIDE_FROM - 270
    ang = [math.radians(arc0 + 270 * i / seg) for i in range(seg + 1)]
    outline = [(x + 830 * math.sin(q), z + 830 * math.cos(q)) for q in ang] + [(x + 300 * math.sin(q), z + 300 * math.cos(q)) for q in reversed(ang)]
    a.add("balcony", prism(outline, top - 36, top, {"top": "planks", "side": "gold", "bottom": "dark_wood"}), max_edge=600)
    circ = lambda q: (x + 812 * math.sin(q), top, z + 812 * math.cos(q))
    first = [q for q in ang if math.degrees(q) < -90 - 9.5]
    second = [q for q in ang if math.degrees(q) > -90 + 9.5]
    for part, ends in ((first, (None, math.radians(-90 - 9.5))), (second, (math.radians(-90 + 9.5), None))):
        qs = ([ends[0]] if ends[0] is not None else []) + part + ([ends[1]] if ends[1] is not None else [])
        rail_(k, [circ(q) for q in qs], (x, z), 120)
    q = math.radians(arc0 + 2)
    rail_(k, [(x + d_ * math.sin(q), top, z + d_ * math.cos(q)) for d_ in (812, 420)], (x + 600 * math.sin(q + 0.5), z + 600 * math.cos(q + 0.5)), 120)
    # jetty of planks towards the wheel
    px0, px1 = l.PLANK_X, x - 800
    a.add("plank", box(px0, top - 30, z - 135, px1, top, z + 135, {"top": "planks", "side": "gold", "bottom": "dark_wood"}))
    for s in (-1, 1):
        m += strut((x - 440, top - 420, z + s * 90), (px0 + 90, top - 34, z + s * 100), 22, "white_wood")
        m += p.post(px0 + 16, z + s * 122, 10, top, top + 150, "gold") + p.globe(px0 + 16, top + 168, z + s * 122, 26, 12, 7, "lamp") + cylinder(px0 + 16, top + 136, z + s * 122, 15, 12, 8, "gold", r2=20)
        k.glow(px0 + 16, top + 168, z + s * 122, "glow", WARM, 800, 0.9)
    for i in range(16):                               # brackets of the balcony
        q = math.radians(arc0 + 8 + 254 * i / 15)
        m += strut((x + 410 * math.sin(q), top - 260, z + 410 * math.cos(q)), (x + 780 * math.sin(q), top - 36, z + 780 * math.cos(q)), 14, "dark_wood", n=3)
    # lantern room and roof
    room = lathe([(330, top), (330, top + 340)], 8, "red_panel", x, z, smooth=False, start=22.5)
    for i in range(8):
        room += picture(0, top + 185, 330 * math.cos(math.pi / 8) + 3, 150, 200, "window").rot_y(45 * i).move(x, 0, z)
    room += p.band(x, z, 336, top + 6, top + 60, 8, start=22.5)
    a.add("helter_room", room)
    a.add("helter_roof", lathe([(480, top + 330), (220, top + 620), (14, top + 1000)], 8, "blue_cloth", x, z, smooth=False, start=22.5)
          + lathe([(330, top + 332), (480, top + 330)], 8, "dark_wood", x, z, smooth=False, start=22.5))
    ring_ = circle(x, z, 480, 8, start=math.pi / 8)
    for q, w in zip(ring_, ring_[1:] + ring_[:1]):
        ln = math.dist(q, w)
        m.face((q[0], top + 230, q[1]), (w[0], top + 230, w[1]), (w[0], top + 334, w[1]), (q[0], top + 334, q[1]), mat="blue_edge", uv=[(0, 5), (400, 5), (400, 150), (0, 150)])
    m += p.globe(x, top + 1010, z, 40, 6, 4, "lamp") + p.flag(top + 1040, 220).move(x, 0, z)
    k.glow(x, top + 1010, z, "glow_big", WARM, 1500, 0.7)
    a.light(x, top + 300, z + 560, WARM, 1100, 1.0)
    a.light(x - 560, top + 300, z, WARM, 1100, 1.0)
    k.a.obj("MODEL_NONE", "bhvMncSlideView", (x, y, z), note="camera for the slide")
    # the door is nailed shut
    f = math.radians(l.HELTER_DOOR)
    dy, dr = y, 452
    door = picture(0, 180, 0, 190, 330, "door") + p.sign_board("sign_closed", 230, 90, 14).rot_z(-9).move(0, 170, 22)
    door += box(-140, 300, 4, 140, 330, 24, "planks").rot_z(14, 0, 315) + box(-140, 70, 4, 140, 100, 24, "planks").rot_z(-8, 0, 85)
    door += p.sign_board("sign_slide", 520, 250, 24).move(0, 400, 30)
    m += door.rot_x(-1.5).rot_y(l.HELTER_DOOR).move(x + dr * math.sin(f), dy, z + dr * math.cos(f))
    for h, q in ((700, 20), (1300, 60), (1900, 330), (1150, 200), (1750, 240), (900, 290)):
        rr = lerp(470, 400, h / (top - y)) + 2
        g = math.radians(q)
        m += picture(0, 0, 0, 130, 180, "window").rot_x(-1.5).rot_y(q).move(x + rr * math.sin(g), y + h, z + rr * math.cos(g))
    a.add("helter_parts", m, col=False)
    k.pool(x - 700, z + 800, 600)


# -- Boo Mountain --------------------------------------------------------------------------------------------------------
def outline_bulbs(k, poly, y, mat="bulbs_blue", skip=None):
    """Bulbs along the top edge of a step; the outline runs clockwise on the map."""
    m = Mesh()
    for a, b in zip(poly, poly[1:] + poly[:1]):
        ln = math.dist(a, b)
        nx, nz = (b[1] - a[1]) / ln * 62, -(b[0] - a[0]) / ln * 62
        parts = 4
        for i in range(parts):
            q, w = lerp(a, b, i / parts), lerp(a, b, (i + 1) / parts)
            c = ((q[0] + w[0]) / 2 + nx, (q[1] + w[1]) / 2 + nz)
            if skip and skip(*c):
                continue
            u = max(1, round(ln / parts / 360)) * 360
            f = [(q[0] + nx, y - 92, q[1] + nz), (w[0] + nx, y - 92, w[1] + nz), (w[0] + nx, y - 30, w[1] + nz), (q[0] + nx, y - 30, q[1] + nz)]
            m += Mesh().face(*f, mat=mat, uv=[(0, 0), (u, 0), (u, 90), (0, 90)])
    k.a.add("step_bulbs", m.flip(), col=False, ao=False)


def drape(k, poly, y, skip=None):
    """The step wears a sheet: a thick soft lip round its edge and a scalloped hem below, like a ghost's."""
    lip, hem_, run = Mesh(), Mesh(), 0.0
    prof = [(2, 3), (34, -6), (56, -32), (56, -98), (30, -124), (2, -128)]                # out from the wall, down from the top
    n = len(poly)
    outward = []
    for i in range(n):                                # mitred corners
        a, b, c = poly[i - 1], poly[i], poly[(i + 1) % n]
        u = norm(((b[1] - a[1]), 0, -(b[0] - a[0])))
        w = norm(((c[1] - b[1]), 0, -(c[0] - b[0])))
        m_ = norm((u[0] + w[0], 0, u[2] + w[2]))
        k_ = 1 / max(0.6, m_[0] * u[0] + m_[2] * u[2])
        outward.append((m_[0] * k_, m_[2] * k_))
    for i in range(n):
        a, b, na, nb = poly[i], poly[(i + 1) % n], outward[i], outward[(i + 1) % n]
        ln, parts = math.dist(a, b), max(2, round(math.dist(a, b) / 260))
        for j in range(parts):
            q, w = lerp(a, b, j / parts), lerp(a, b, (j + 1) / parts)
            nq, nw = lerp(na, nb, j / parts), lerp(na, nb, (j + 1) / parts)
            mid = ((q[0] + w[0]) / 2 + (nq[0] + nw[0]) * 30, (q[1] + w[1]) / 2 + (nq[1] + nw[1]) * 30)
            u0, u1 = run + ln * j / parts, run + ln * (j + 1) / parts
            if skip and (skip(*mid) or skip(*q) or skip(*w)):
                continue
            pt = lambda e, ne, d, h: (e[0] + ne[0] * d, y + h, e[1] + ne[1] * d)
            for (d0, h0), (d1, h1) in zip(prof, prof[1:]):
                lip.face(pt(q, nq, d1, h1), pt(w, nw, d1, h1), pt(w, nw, d0, h0), pt(q, nq, d0, h0), mat="ghost", smooth=True)
            hem_.face(pt(q, nq, 58, -395), pt(w, nw, 58, -395), pt(w, nw, 32, -110), pt(q, nq, 32, -110), mat="hem", uv=[(u0, 6), (u1, 6), (u1, 290), (u0, 290)])
        run += round(ln / 380) * 380
    flipped = polygon_normal(lip.faces[0].pts)[1] < 0
    k.a.add("sheet_lip", lip.flip() if flipped else lip, col=False)
    k.a.add("sheet_hem", hem_.flip() if flipped else hem_, col=False, ao=False)


def ghost_tip(r, h):
    """The curled tip of a sheet."""
    return tube([(0, -20, 0), (0, h * 0.34, 0), (r * 0.12, h * 0.66, 0), (r * 0.55, h * 0.92, 0), (r * 1.15, h * 0.90, 0), (r * 1.32, h * 0.72, 0)], r, 8, "ghost", scales=[1.0, 0.72, 0.46, 0.32, 0.2, 0.05], caps=False)


def mountain(k):
    a, t = k.a, l.TRACK_FINE
    # the ramp is a bridge where it crosses the alley
    (ax, az), (bx, bz), w, _, _ = l.MOUNTAIN_RAMP
    h, ln = l.ramp_height(l.MOUNTAIN_RAMP), math.dist((ax, az), (bx, bz))
    span = [(lerp(ax, bx, q), h(lerp(ax, bx, q), lerp(az, bz, q)) + 8, lerp(az, bz, q)) for q in ((1960 - az) / (bz - az), (2420 - az) / (bz - az))]
    a.add("alley_bridge", road(span, w + 24, {"top": "planks", "side": "gold", "bottom": "dark_wood"}, thick=60))
    for s in (-1, 1):
        ox, oz = s * (bz - az) / ln * (w / 2 - 14), -s * (bx - ax) / ln * (w / 2 - 14)
        rail_(k, [(x + ox, y, z + oz) for x, y, z in span], ((span[0][0] + span[1][0]) / 2, (span[0][2] + span[1][2]) / 2), posts=230)
    roof, open_ = Mesh(), {}                         # a lid over the trench, out of the trench's own triangles
    for f, zone in k.land.tris:
        if zone.name == "trench":
            q = [k.land.co[i] for i in f]
            roof.face(*[(x, l.STEP_1, z) for x, z in q], mat="plaster_top").face(*[(x, l.STEP_1 - 50, z) for x, z in q[::-1]], mat="plaster_dark")
            for i, j in zip(f, f[1:] + f[:1]):
                if not open_.pop((j, i), None):
                    open_[(i, j)] = (k.land.co[i], k.land.co[j])
    for (xa, za), (xb, zb) in open_.values():        # its two ends
        mx, mz, ln = (xa + xb) / 2, (za + zb) / 2, math.dist((xa, za), (xb, zb))
        if k.land.zone(mx - (zb - za) / ln * 6, mz + (xb - xa) / ln * 6).name not in ("step_1", "trench"):
            roof.face((xa, l.STEP_1 - 50, za), (xb, l.STEP_1 - 50, zb), (xb, l.STEP_1, zb), (xa, l.STEP_1, za), mat="plaster")
    a.add("tunnel_roof", roof, max_edge=420)
    near_ramp = lambda x, z: l.inside(x, z, l.ramp_poly(l.MOUNTAIN_RAMP)) or l.inside(x, z, l.TRENCH)
    fx, fz, yaw = l.FACE                              # behind the ghost's face the step is bare, or the cloth would come out of its cheeks
    fs, fc = math.sin(math.radians(yaw)), math.cos(math.radians(yaw))
    at_face = lambda x, z: abs((x - fx) * fc - (z - fz) * fs) < 1040 and (x - fx) * fs + (z - fz) * fc > -420
    bare = lambda x, z: near_ramp(x, z) or at_face(x, z)
    drape(k, l.STEP_1_POLY, l.STEP_1, bare)
    drape(k, l.STEP_2_POLY, l.STEP_2, lambda x, z: l.inside(x, z, l.ramp_poly(l.MOUNTAIN_RAMP_2)))
    drape(k, l.STEP_3_POLY, l.STEP_3)
    outline_bulbs(k, l.STEP_1_POLY, l.STEP_1, "bulbs_blue", bare)
    outline_bulbs(k, l.STEP_2_POLY, l.STEP_2, "bulbs_blue", lambda x, z: l.inside(x, z, l.ramp_poly(l.MOUNTAIN_RAMP_2)))
    outline_bulbs(k, l.STEP_3_POLY, l.STEP_3, "bulbs")
    # the ghost whose mouth is the tunnel
    fx, fz, yaw = l.FACE
    g = k.ground(fx - 200, fz - 60) - 10
    half = [(270, 0), (980, 0), (1010, 330), (960, 760), (800, 1130), (520, 1370), (180, 1480)]
    mouth = [(-290, 0), (-300, 560), (-220, 740), (0, 815), (220, 740), (300, 560), (290, 0)]
    out = [(290, 0)] + half[1:] + [(-x, y) for x, y in reversed(half[1:])] + mouth[:-1]
    z0, z1 = -230, 0
    def plate(out):
        m = Mesh()
        for tri in triangulate(out):
            q = [out[i] for i in tri]
            if (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[1][1] - q[0][1]) * (q[2][0] - q[0][0]) < 0:
                q = q[::-1]
            m.face(*[(x, y, z1) for x, y in q], mat="ghost")
            m.face(*[(x, y, z0) for x, y in q[::-1]], mat="ghost")
        for (xa, ya), (xb, yb) in zip(out, out[1:] + out[:1]):
            inner = abs(xa) <= 300 and abs(xb) <= 300 and max(ya, yb) <= 815
            m.face((xa, ya, z1), (xa, ya, z0), (xb, yb, z0), (xb, yb, z1), mat="red_paint" if inner else "ghost", smooth=not inner)
        return m

    m = plate(out)
    upright = [(1000, 0), (1000, 720), (800, 1130), (520, 1370), (180, 1480)]             # collision: no side leans, or it counts as a floor
    solid = plate([(300, 0)] + upright + [(-x, y) for x, y in reversed(upright)] + [(-300, 0), (-300, 560), (-220, 740), (0, 815), (220, 740), (300, 560)])
    jaw = l.TUNNEL - g
    m += box(-292, 0, -260, 292, jaw, 40, {"side": "ghost", "top": "red_paint"}, skip=("bottom",))
    solid += box(-292, 0, -260, 292, jaw, 40, skip=("bottom",))
    place = lambda q: q.rot_y(yaw).move(fx, g, fz)
    for s in (-1, 1):
        m += picture(s * 400, 1010, 8, 300, 400, "ghost_eye") if s > 0 else Mesh().face((-550, 810, 8), (-250, 810, 8), (-250, 1210, 8), (-550, 1210, 8), mat="ghost_eye", uv=[(1, 0), (0, 0), (0, 1), (1, 1)])
        m += p.slab([(s * 250, 1230), (s * 590, 1330), (s * 570, 1395), (s * 240, 1290)][::s], 0, 30, "ghost_shade", "ghost_shade")         # brows
        m += sphere(0, 0, 0, 150, 8, 6, "ghost", ry=105).scale(1, 1, 1.5).rot_x(-14).rot_y(s * 24).move(s * 880, 500, 60)                      # stubby arms
        tooth = [(-60, 0), (0, -120), (60, 0)]
        for tx_, ty, w in ((95, 806, 1.0), (218, 750, 0.8)):
            m += p.slab([(s * tx_ + q * w, ty + r_ * w) for q, r_ in tooth], -30, 26, "cream_paint", "cream_paint")
    m += p.ribbon(mouth[1:-1][::-1], -64, 6, "bulbs_blue").flip()
    a.add("ghost_face", place(m), col=False)
    a.collision("ghost_face_solid", place(solid))
    a.add("ghost_sign", place(p.sign_board("sign_mountain", 520, 240).move(0, 1465, -60) + p.post(-180, -90, 14, 1380, 1480, "gold") + p.post(180, -90, 14, 1380, 1480, "gold")), col=False)
    on = lambda dx, dy, dz: (fx + dx * math.cos(math.radians(yaw)) + dz * math.sin(math.radians(yaw)), g + dy, fz - dx * math.sin(math.radians(yaw)) + dz * math.cos(math.radians(yaw)))
    for s in (-1, 1):
        a.light(*on(s * 700, 420, 620), (0.75, 0.8, 1.0), 1500, 1.1, shadow=False)
        q = on(s * 760, 0, 460)                         # footlights
        k.a.add("footlight", (p.post(0, 0, 16, 0, 60, "iron") + p.globe(0, 74, 0, 34, 6, 4, "lamp_blue")).move(q[0], k.ground(q[0], q[2]), q[2]), col=False)
    # inside: green and blue lamps, painted spooks
    tun = l.tunnel()
    for n_, i in enumerate(tun[4::7]):
        x, y, z = t[i]
        sx, sz = side_of(i)
        s = 1 if n_ % 2 else -1
        a.light(x + sx * s * 180, 640, z + sz * s * 180, (0.4, 1.0, 0.7) if n_ % 2 else (0.7, 0.45, 1.0), 900, 1.5, shadow=False)
        a.add("spook", picture(0, 0, 0, 150, 300, "poster_boo", math.degrees(math.atan2(-sx * s, -sz * s))).move(x + sx * s * 238, 680, z + sz * s * 238), col=False, ao=False)
    # the way out: a timber frame along the slanting wall
    i = tun[-1]
    (xa, za), (xb, zb) = next((q, w) for q, w in zip(l.STEP_1_POLY, l.STEP_1_POLY[1:]) if q[0] < t[i + 1][0] + 40 < w[0] and q[1] > 2600)
    ln, d = math.dist((xa, za), (xb, zb)), l.tangent(i)
    nx, nz = (zb - za) / ln, -(xb - xa) / ln
    s = ((xa - t[i][0]) * nx + (za - t[i][2]) * nz) / (d[0] * nx + d[2] * nz)
    x, z = t[i][0] + d[0] * s, t[i][2] + d[2] * s
    yaw2, w = math.degrees(math.atan2(nx, nz)), 500 / abs(d[0] * nx + d[2] * nz)
    a.add("tunnel_portal", arch(w + 170, 640, 70, w - 20, 535, "dark_wood", square=True).rot_y(yaw2).move(x + nx * 20, l.TUNNEL - 20, z + nz * 20), col=False)
    a.add("tunnel_portal_lamps", p.ribbon([(w / 2 + 70, 0), (-w / 2 - 70, 0)], 70, 0, "bulbs_blue").move(0, 625, 58).rot_y(yaw2).move(x + nx * 20, l.TUNNEL - 10, z + nz * 20), col=False)
    # painted tops: curled tips of the sheet
    cone_, tips = Mesh(), Mesh()
    for x, z, r, h, y in ((3080, 4300, 170, 420, l.STEP_1), (3420, 4540, 130, 300, l.STEP_1), (5560, 3820, 180, 460, l.STEP_1), (5300, 4300, 140, 330, l.STEP_1), (4960, 2560, 120, 280, l.STEP_1),
                          (4950, 4260, 110, 300, l.STEP_2), (3420, 2450, 130, 330, l.STEP_1)):
        cone_ += ghost_tip(r * 0.8, h * 1.15).rot_y(x % 360).move(x, y, z)
        tips += lathe([(r * 0.8, -20), (r * 0.6, h * 0.35), (0, h)], 6, None, smooth=False).move(x, y, z)
    a.add("tips", cone_, col=False)
    a.collision("tips_solid", tips)
    for x, z in ((3400, 3300), (5480, 3560), (4560, 2480)):
        k.lamp(x, z, 380, blue=True, pool=0)


# -- human cannonball ------------------------------------------------------------------------------------------------------
def cannon(k):
    x, z = l.CANNON
    y = l.TERRACE
    a = k.a
    a.add("cannon_stage", lathe([(420, y - 10), (420, y + 60), (390, y + 60)], 12, ["ring_kerb", "gold"], x, z, smooth=False)
          + ring(x, y + 60, z, 170, 392, 12, "planks") + ring(x, y + 60, z, 132, 170, 12, "gold"))
    a.add("cannon_well", lathe([(132, y - 5), (132, y + 60)], 12, "iron", x, z, smooth=False).flip())
    for s in (-1, 1):
        rx, rz = x + 210 - s * 60, z + s * 345             # at the back, or they would stand before the sign
        a.add("cannon_flag", p.post(rx, rz, 14, y + 60, y + 520, "gold") + p.flag(500, 160).move(rx, y, rz), col=False)
    a.add("cannon_sign", p.sign_board("sign_cannon", 640, 300, 24).rot_y(-70).move(x + 120, y + 470, z - 390)
          + p.post(x + 72, z - 617, 16, y, y + 740, "gold") + p.post(x + 224, z - 200, 16, y, y + 740, "gold"), col=False)
    a.add("cannon_steps", ramp(0, 0, 0, 260, 180, 60, {"top": "planks", "side": "gold"}, 180).move(x, y, z + 590))
    # the barrel looks at BB * 256 + 90 degrees and turns 90 to both sides: here 330, so 240 to 60. The signal box (233) and the balcony (187) stay out of reach
    a.obj("MODEL_CANNON_BASE", "bhvCannon", (x, y + 60, z), 330, "0xAB << 16", note="human cannonball")
    k.lamp(x - 470, z + 330, 400)
    k.lamp(x + 420, z + 400, 400)


def build(k):
    cart(k.L)
    coaster(k)
    station(k)
    signal_box(k)
    wheel(k)
    carousel(k)
    striker(k)
    helter(k)
    mountain(k)
    cannon(k)
