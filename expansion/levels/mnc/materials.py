"""Every material of the course, the light and the sky."""
import texgen as tg
from sm64kit import vanilla

import tex as t


def add(L):
    m = L.material
    # -- ground
    m("grass", t.grass(), 520, "SURFACE_NOISE_DEFAULT")
    m("dirt", t.dirt(), 520, "SURFACE_NOISE_DEFAULT")
    m("cobble", t.wet_cobble(wet=0.3), 480, "SURFACE_NOT_SLIPPERY")
    m("pebbles", t.pebbles(), 700, "SURFACE_NOISE_DEFAULT")
    m("lakebed", t.dirt(), 900, tint=(0.4, 0.5, 0.8))
    m("rock", t.rock(), 900)
    m("blocks", tg.bricks(64, 64, "#77749c", "#33304e", 4, 2, seed=4), 560)
    m("kerb", tg.speckle(32, 32, "#a4a2c4", 0.14, 8, 3), 300)
    # -- wood and cloth
    m("planks", tg.planks(64, 64, "#8a6650", 4, seed=2), 420)
    m("planks_up", tg.planks(64, 64, "#75543f", 4, vertical=True, seed=5), 420)
    m("dark_wood", tg.bark(32, 32, "#58403a", 3), 260)
    m("white_wood", tg.bark(32, 32, "#d8cfc2", 7), 300)
    m("red_cloth", t.canvas(t.RED, t.CREAM), 420)
    m("blue_cloth", t.canvas("#2c4a9c", t.CREAM), 420)
    m("green_cloth", t.canvas("#2c7a5c", t.CREAM), 420)
    m("gold_cloth", t.canvas("#d89a30", "#8a2a5c"), 420)
    for k, c in (("red", t.RED), ("blue", "#2c4a9c"), ("green", "#2c7a5c"), ("gold", "#d89a30")):
        m(f"{k}_edge", t.valance(c, t.CREAM), (400, 150), layer="alpha", two_sided=True, collide=False)
    # -- paint
    m("red_panel", t.panel("#8a1e2e"), 260)
    m("green_panel", t.panel("#1f5a4c"), 260)
    m("blue_panel", t.panel("#283c80"), 260)
    m("purple_panel", t.panel("#54307c"), 260)
    m("gold", tg.speckle(32, 32, "#e2ac40", 0.16, 4, 8), 200)
    m("red_paint", tg.speckle(32, 32, "#b42a30", 0.14, 4, 9), 260)
    m("cream_paint", tg.speckle(32, 32, "#eadcb8", 0.10, 4, 5), 260)
    m("blue_paint", tg.speckle(32, 32, "#34509c", 0.14, 4, 5), 260)
    m("iron", tg.speckle(32, 32, "#4a4868", 0.2, 8, 5), 200)
    m("black", tint=(0.035, 0.03, 0.07), shade=False)
    m("shelf", t.shelf(), 360, fit=False)
    m("window", t.window(), fit=True, shade=False)
    m("window_dark", t.window(), fit=True, tint=(0.32, 0.36, 0.7), shade=False)
    m("door", t.panel("#5a3a28", t.GOLD, seed=4), fit=True)
    m("hub", t.hub(), fit=True, layer="alpha", collide=False)
    m("crate", t.crate(), fit=True)
    m("barrel", t.barrel(), (400, 170))
    m("popcorn", t.popcorn(), 110, shade=False)
    m("duck", tint=(1.0, 0.82, 0.2))
    m("duck_bill", tint=(0.95, 0.45, 0.12))
    m("swan", tint=(0.93, 0.93, 1.0))
    m("moon", t.moon_face(), 260, shade=False, fog=False)
    m("scale", t.scale(), fit=True, shade=False)
    m("plaster", t.rock(dark="#3a2a68", light="#9a84cc", seed=8), 760)
    m("plaster_top", t.plaster("#8f7cc4"), 420, "SURFACE_NOT_SLIPPERY")
    m("plaster_dark", t.rock(dark="#1c1438", light="#5a4a88", seed=8), 760)
    m("ghost", t.plaster("#e4e6f8", 0.12), 420)
    m("ghost_eye", t.ghost_eye(), fit=True, shade=False, layer="alpha", collide=False)
    m("barber", t.barber(), (460, 460))
    m("slide", t.slide(), (300, 300), "SURFACE_VERY_SLIPPERY")
    m("slide_wall", tg.speckle(32, 32, "#e2ac40", 0.16, 4, 8), 200)
    m("skirt", tg.planks(64, 64, "#5c4638", 6, vertical=True, seed=5), 420)
    m("ghost_shade", tint=(0.52, 0.54, 0.75))
    m("horse_dark", tg.speckle(32, 32, "#5a4a7c", 0.14, 4, 5), 260)
    m("gold_paint", tg.speckle(32, 32, "#e2ac40", 0.12, 4, 5), 260)
    m("bell", tg.metal(32, 32, "#d8a83c"), 220)
    m("pad_star", t.pad_star(), fit=True)
    m("ring_kerb", t.ring_kerb(), (300, 90))
    m("tent_cloth", t.canvas(t.RED, t.CREAM), 700)
    m("star_cloth_big", t.star_canvas(), 900)
    m("barber_small", t.barber(), (290, 290))
    m("bleacher", t.bleacher(), 420)
    m("row_front", t.row_front(), (300, 95))
    m("carpet", t.carpet(), 460)
    m("sawdust", t.sawdust(), 700)
    m("pad_star_flat", t.pad_star(), 320)
    m("crowd", t.crowd(), (640, 154), layer="alpha", shade=False, tint=(0.75, 0.72, 0.85), two_sided=True, collide=False)
    m("beam", t.soft_beam(), fit=True, tint=(1.0, 0.9, 0.62), layer="transparent", shade=False, two_sided=True, collide=False, alpha=0.2)
    for k, c in (("red", (0.92, 0.2, 0.24)), ("blue", (0.25, 0.45, 0.95)), ("gold", (1.0, 0.74, 0.16)), ("green", (0.2, 0.75, 0.42)), ("purple", (0.66, 0.3, 0.86))):
        m(f"balloon_{k}", tint=c)
    for k, c in (("red", (1.0, 0.3, 0.3)), ("gold", (1.0, 0.82, 0.3)), ("blue", (0.45, 0.7, 1.0))):
        m(f"confetti_{k}", tint=c, shade=False, two_sided=True, collide=False)
    m("spot_pool", tg.glow(32, 32, "#ffe8b0", 0.7), fit=True, layer="transparent_decal", shade=False, collide=False, alpha=0.5)
    m("balloon_star", t.balloon_star(), fit=True, layer="alpha", shade=False, collide=False)
    m("sign_exit", t.board("EXIT", paint="#1f5a4c"), fit=True, shade=False)
    m("purple_cloth", t.canvas("#4c2c80", "#d8a838"), 420)
    m("ghost_head", t.ghost_head(), fit=True, layer="alpha", collide=False)
    for name, text_, paint in (("boats", "SWAN BOATS", "#1c5a6c"), ("teacups", "TEACUPS", "#283c80"), ("photo", "SAY BOO!", "#7a1c2c")):
        m(f"sign_{name}", t.board(text_, paint=paint), fit=True, shade=False, tint=(0.88, 0.86, 0.92))
    m("carousel_panel", t.carousel_panel(), fit=True)
    m("star_cloth", t.star_canvas(), 420)
    for name, text_, paint in (("tickets", "TICKETS", "#7a1c2c"), ("popcorn", "POPCORN", "#a8281c"), ("ducks", "DUCKS", "#1c5a6c"), ("hoopla", "HOOPLA", "#54307c"),
                               ("toffee", "TOFFEE\nAPPLES", "#7a1c2c"), ("prizes", "PRIZES", "#1f5a4c"), ("lucky", "LUCKY\nDIP", "#283c80"),
                               ("lemonade", "LEMONADE", "#8a6a14"), ("fortune", "FORTUNES", "#30205c"), ("coaster", "GHOST\nCOASTER", "#30205c"),
                               ("wheel", "GIANT\nWHEEL", "#1c3a6c"), ("striker", "TEST YOUR\nPOUND", "#8a1e2e"), ("slide", "HELTER\nSKELTER", "#8a1e2e"),
                               ("closed", "CLOSED", "#5a4636"), ("bigtop", "BIG TOP\nTONIGHT", "#8a1e2e"), ("mountain", "MOUNT\nBOO", "#30205c"),
                               ("cannon", "HUMAN\nCANNONBALL", "#8a1e2e"), ("danger", "TRACK\nOUT", "#c08a14"), ("carousel", "CAROUSEL", "#7a1c2c")):
        m(f"sign_{name}", t.board(text_, paint=paint), fit=True, shade=False, tint=(0.88, 0.86, 0.92))
    for name, img in (("boo", t.poster_boo()), ("star", t.poster_star()), ("moon", t.poster_moon())):
        m(f"poster_{name}", img, fit=True)
    # -- light
    m("bulbs", t.bulbs(), (4 * 90, 90), shade=False, fog=False, scroll=(1.0, 0), step=0.25)
    m("bulbs_blue", t.bulbs("#e8f4ff", "#58a8ff", "#28386c", "#181c50"), (4 * 90, 90), shade=False, fog=False, scroll=(-1.0, 0), step=0.25)
    m("bulbs_on", t.bulbs(lit=(1, 1, 1, 1)), (4 * 90, 90), shade=False, fog=False)
    m("string", t.bulb_string(), (240, 120), layer="alpha", shade=False, fog=False, two_sided=True, collide=False, scroll=None)
    m("lamp", tint=(1, 0.93, 0.66), shade=False, fog=False)
    m("lamp_red", tint=(1.0, 0.42, 0.26), shade=False, fog=False)
    m("lamp_blue", tint=(0.7, 0.88, 1), shade=False, fog=False)
    m("glow", tg.glow(32, 32, "#ffffff", 1.6), fit=True, layer="transparent", shade=False, fog=False, collide=False)          # park.halos() colours it
    m("pool", tg.glow(32, 32, "#ffa850", 1.3), fit=True, layer="transparent_decal", shade=False, collide=False, alpha=0.42)
    m("pool_blue", tg.glow(32, 32, "#80a8ff", 1.3), fit=True, layer="transparent_decal", shade=False, collide=False, alpha=0.35)
    # -- the staff, the guests and their things
    m("guest", t.plaster("#dcdcf6", 0.08), 300)
    m("guest_face", t.guest_face(), fit=True, shade=False, layer="alpha", collide=False)
    m("guest_worried", t.guest_face(True), fit=True, shade=False, layer="alpha", collide=False)
    m("hat_black", tint=(0.12, 0.10, 0.24))
    m("straw", t.straw(), 90)
    m("toffee", tint=(0.86, 0.09, 0.12))
    m("lemonade", tint=(1.0, 0.86, 0.36), shade=False)
    m("tea", tint=(0.69, 0.39, 0.17))
    m("china", tg.speckle(32, 32, "#f6ead0", 0.06, 4, 5), 260)
    for i, (kind, c) in enumerate((("dots", "#c03038"), ("moons", "#54307c"), ("zig", "#d8922c"), ("stars", "#2c7a5c"), ("stripes", "#3458a8"))):
        m(f"cup_{i}", t.cup_band(kind, c), fit=True)
    m("cart_back", t.cart_back(), fit=True)
    m("cart_side", t.cart_side(), fit=True)
    m("cart_paint", tg.speckle(32, 32, "#6a34a0", 0.14, 4, 9), 260)
    m("saddle_star", t.saddle_cloth("#a02838"), fit=True, two_sided=True)
    m("saddle_moon", t.saddle_cloth("#2c4a9c", "moon"), fit=True, two_sided=True)
    m("horse_eye", t.horse_eye(), fit=True, shade=False, layer="alpha", collide=False)
    for i in (0, 1):
        m(f"flame_{i}", t.flame(i), fit=True, layer="alpha", shade=False, fog=False, two_sided=True, collide=False)
    m("hem", t.hem(), (380, 380), layer="alpha", two_sided=True, collide=False)
    m("sheet", t.drape(), 380)
    m("embers", t.rock(dark="#2a0a08", light="#ff7a28", seed=5), 170, shade=False)
    m("coal", t.rock(dark="#0c0a18", light="#3a3850", seed=12), 300)
    m("stripes_warn", tg.stripes(32, 32, "#d83434", "#f6efe0", angle=45), 120)
    m("sign_noentry", t.no_entry(), fit=True, shade=False)
    m("sign_shed", t.board("CART SHED", paint="#30205c"), fit=True, shade=False, tint=(0.88, 0.86, 0.92))
    m("sign_artists", t.board("ARTISTS", paint="#1f5a4c"), fit=True, shade=False, tint=(0.88, 0.86, 0.92))
    m("poster_show", t.poster_show(), fit=True)
    m("skybeam", t.soft_beam(), fit=True, tint=(1.0, 0.92, 0.72), layer="transparent", shade=False, fog=False, two_sided=True, collide=False, alpha=0.42)
    # -- cut-outs
    m("fence", t.fence(), (330, 330), layer="alpha", two_sided=True, collide=False)
    m("fir", t.fir(), fit=True, layer="alpha", two_sided=True, collide=False, foliage=True, tint=(1.0, 1.0, 1.0))
    m("fir_skirt", t.fir_skirt(), layer="alpha", two_sided=True, collide=False, fit=True, tint=(1.5, 1.5, 1.35))
    m("treeline", t.treeline(), (3000, 900), layer="alpha", two_sided=True, collide=False, shade=False)
    m("lattice", t.lattice(), (400, 400), layer="alpha", two_sided=True, collide=False)
    m("track", t.track(), (300, 400))
    m("truss", t.truss(), (300, 130), layer="alpha", two_sided=True, collide=False)
    m("water", t.moon_water(), 1500, layer="transparent", alpha=0.8, scroll=(0.012, 0.02), collide=False, two_sided=True)

    L.sun((-0.35, 0.8, -0.55), color=(0.26, 0.30, 0.50), ambient=(0.40, 0.40, 0.66), ground=(0.24, 0.20, 0.38), ao=0.6, ao_dist=800, shadow=0.6,
          max_edge=700)
    L.fog((0.205, 0.135, 0.345), 984, 1000)
    L.skybox("sky", t.sky())
