"""Draws a map of the level: python3 plan.py out.png"""
import math
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "kit"))
from PIL import Image, ImageDraw

import layout as l
from mesh import circle

K, S = 8000, 0.1
im = Image.new("RGB", (int(2 * K * S), int(2 * K * S)), "#20202c")
d = ImageDraw.Draw(im)
px = lambda p: ((p[0] + K) * S, (p[-1] + K) * S)
poly = lambda pts, c, o=None: d.polygon([px(p) for p in pts], fill=c, outline=o)
poly(l.CLIFF, "#244a38", "#ffffff")
poly(l.LAKE, "#20407a")
poly(l.JETTY, "#806040")
poly(circle(0, 0, 1950, 24), "#707088")
poly([(-550, 4300), (550, 4300), (550, 1700), (-550, 1700)], "#707088")
poly(l.HILL_POLY, "#3c7050"); poly(l.TERRACE_POLY, "#3c7050")
poly(l.STEP_1_POLY, "#6a5a90"); poly(l.STEP_2_POLY, "#8a7ab0"); poly(l.STEP_3_POLY, "#b0a0d8")
t = [l.TRACK_FINE[i] for i in l.tunnel()]
for r in (l.HILL_RAMP, l.BACK_RAMP, l.TERRACE_RAMP, l.MOUNTAIN_RAMP, l.MOUNTAIN_RAMP_2):
    poly(l.ramp_poly(r), "#a08060")
poly(l.strip([(q[0], q[2]) for q in t], 250), "#302050")
ring = lambda x, z, r, c: d.ellipse([*px((x - r, z - r)), *px((x + r, z + r))], outline=c, width=3)
ring(*l.CAROUSEL, 820, "#ff60a0"); ring(*l.TENT, l.TENT_R, "#ff4040"); ring(*l.HELTER, 650, "#ffd040"); ring(*l.STRIKER, 200, "#ffffff")
ring(*l.FIRE, 150, "#ff8000"); ring(*l.POND, 420, "#60c0ff"); ring(*l.START, 60, "#ff0000")
d.line([px((l.WHEEL[0] - l.WHEEL_R - 210, l.WHEEL[2])), px((l.WHEEL[0] + l.WHEEL_R + 210, l.WHEEL[2]))], fill="#ffff00", width=8)
for i, p in enumerate(l.TRACK_FINE):
    q = l.TRACK_FINE[(i + 1) % len(l.TRACK_FINE)]
    h = min(255, max(0, int(p[1] / 2400 * 255)))
    d.line([px(p), px(q)], fill=(255, 0, 0) if l.in_gap(p) else (h, 255 - h // 2, 255), width=4)
for p in l.TRACK_POINTS:
    d.text(px(p), str(p[1]), fill="#ffffff")
for v in range(-7000, 8000, 1000):
    d.line([px((v, -K)), px((v, K))], fill="#404050"); d.line([px((-K, v)), px((K, v))], fill="#404050")
    d.text(px((v, -7950)), str(v), fill="#a0a0a0"); d.text(px((-7950, v)), str(v), fill="#a0a0a0")
im.save(sys.argv[1])
slopes = []
for i, p in enumerate(l.TRACK_FINE):
    q = l.TRACK_FINE[(i + 1) % len(l.TRACK_FINE)]
    slopes.append(math.degrees(math.atan2(q[1] - p[1], math.hypot(q[0] - p[0], q[2] - p[2]))))
print(len(l.TRACK_FINE), "points, slope", round(min(slopes)), "to", round(max(slopes)))
print("steep down:", [(tuple(round(c) for c in l.TRACK_FINE[i]), round(s)) for i, s in enumerate(slopes) if s < -30][::3])
