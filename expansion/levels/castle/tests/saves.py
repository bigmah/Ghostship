#!/usr/bin/env python3
"""Stars of the new courses, the door flags and old save files: python3 expansion/levels/castle/tests/saves.py [folder for pictures]

1. A new file. All four star doors are unlocked with real input, then a star is taken in each new course and saved in the menu.
2. The same file in a new game, through title screen and file select: counters, score pages, pause screens, doors still open.
3. A file as the original version wrote it (version 2, 120 stars): it loads, and the 121st star is saved.
"""
import json
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[4]
OUT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else tempfile.mkdtemp(prefix="castle-saves-")).resolve()
FAILED = []
# name, number of the level, number of the course, area and first node of its painting's room
COURSES = [("TBT", 39, 16, 4), ("WMH", 40, 17, 4), ("SSS", 41, 18, 4), ("MNC", 42, 19, 6), ("SLO", 43, 20, 5)]
DOORS = {"observatory (35)": 1 << 31, "old cellar (15)": 1 << 23, "conservatory (5)": 1 << 21, "royal kitchen (10)": 1 << 22}


def check(ok, what):
    print(("PASS " if ok else "FAIL ") + what)
    if not ok:
        FAILED.append(what)


def play(name, script, save=None):
    """Returns the folder with the save files afterwards."""
    f = OUT / f"{name}.txt"
    f.write_text(script)
    cmd = [sys.executable, str(ROOT / "tools/harness/run.py"), str(f), "--out", str(OUT), "--keep", "--timeout", "240"]
    p = subprocess.run(cmd + (["--save", str(save)] if save else []), capture_output=True, text=True)
    lines = p.stdout.splitlines()
    print("\n".join(l for l in lines if not l.startswith(("SHOT", "PASS", "instance"))))
    check(p.returncode == 0, f"{name}: harness script ({sum(l.startswith('PASS') for l in lines)} checks)")
    home = pathlib.Path(re.search(r"^instance: (.*)$", p.stdout, re.M)[1])
    keep = OUT / f"saves_{name}"
    shutil.rmtree(keep, ignore_errors=True)
    shutil.copytree(home / "saves", keep)
    shutil.rmtree(home, ignore_errors=True)
    return keep


def saved(folder):
    for f in sorted(folder.glob("save_0.json")):
        return json.loads(f.read_text())


def total(d):
    """As the game counts: 7 bits of each main course and of each secret level, five flags."""
    return sum(bin(v & 0x7F).count("1") for v in d["courseStars"].values()) + bin(d["flags"] >> 24 & 0x1F).count("1")


# Up to a door, star flies out, in again. {tp} is in front of it, {aim} on it.
UNLOCK = """
warp LEVEL_CASTLE {area} {node}
tp {tp}
wait 20
{aim}
wait 40
stop
wait 230
{aim}
until {then} 260
stop
wait 90
echo {name} open
"""
DOOR = {
    "observatory": dict(area=2, node="1", tp="-2250 1203 1040 -120", aim="aim -2470 916", then="area == 5"),
    "cellar": dict(area=3, node="0", tp="-814 -1279 2600 0", aim="dir 0", then="area == 6"),
    "conservatory": dict(area=4, node="0", tp="0 0 -2300 180", aim="dir 180", then="room == 3"),
    "kitchen": dict(area=4, node="0", tp="550 0 -950 90", aim="dir 90", then="room == 4"),
}


def script_new():
    s = "boot LEVEL_CASTLE 1\nwait 40\nstars 35\n" + "".join(UNLOCK.format(name=n, **d) for n, d in DOOR.items())
    for i, (name, level, course, area) in enumerate(COURSES):
        s += f"""
warp {level} 1 0x0A 1
wait 40
expect level == {level}
tpobj bhvStar 0
until level == 6 700
wait 30
until action == 0x0C400201 400
expect area == {area}
wait 60
press A
wait 60
expect stars == {36 + i}
"""
    return s + "press START\nwait 30\nshot 1_pause.png\n"


def script_again(stars):
    s = """wait 200
press START
wait 70
shot {n}_files.png
stick -60 40
wait 10
stop
press START
wait 5
"""
    return s


FILE_SELECT = "wait 220\npress START\nwait 90\nshot {n}_files.png\n"
