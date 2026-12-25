#!/usr/bin/env python3
"""Stars of the new courses, the door flags and old save files: python3 expansion/levels/castle/tests/saves.py [folder for pictures]

1. A new file. All four star doors are unlocked with real input, then a star is taken in each new course and saved in the menu.
2. The same file in a new game, through title screen and file select: counters, score pages, pause screens, doors still open.
3. A file as the original version wrote it (version 2, 120 stars): it loads, and the 121st star is saved.
4. Bowser's last words with 120 and with all 155 stars: look at the pictures 4_*.png.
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


WELCOME = "wait 130\n" + "press A\nwait 30\n" * 5  # a course starts with a few pages of text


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
wait 45
stop
until action == 0x105 300
wait 60
press A
until action == 1 200
wait 5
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
    s = "boot LEVEL_CASTLE 0\nfast on\nwait 40\nstars 35\n" + "".join(UNLOCK.format(name=n, **d) for n, d in DOOR.items())
    for i, (name, level, course, area) in enumerate(COURSES):
        s += f"""
warp {level} 1 0x0A 1
{WELCOME}expect level == {level}
tpobj bhvStar {1 if name == "SSS" else 0}
until level == 6 700
until action == 0x127 200
wait 120
press A
wait 60
press A
until action == 1 200
expect area == {area}
expect stars == {36 + i}
wait 10
"""
    return s + "press START\nwait 30\nshot 1_pause.png\n"


START = """wait 220
press START
wait 90
shot {n}_files.png
"""

# the score screen of file A: both pages; back to the files with B twice
SCORES = """stick 0 -64
wait 12
stop
wait 5
press START
wait 60
stick 0 64
wait 10
stop
wait 5
press START
wait 60
shot {n}_scores_1.png
press R
wait 10
shot {n}_scores_2.png
"""

PLAY = """press START
fast on
until stars == {stars} 600
wait 60
echo file loaded
"""


def script_again():
    """Every door opens at once now, without the star."""
    s = START.format(n=2) + PLAY.format(stars=40)
    for name, d in DOOR.items():
        s += "warp LEVEL_CASTLE {area} {node}\ntp {tp}\nwait 20\n{aim}\nuntil {then} 160\nstop\nwait 90\necho {name} still open\n".format(name=name, **d)
    s += "press START\nwait 30\nshot 2_pause_castle.png\n"
    for k in range(4):  # up through the list, to the new courses
        s += "stick 0 80\nwait 4\nstop\nwait 8\n" * 5 + f"shot 2_pause_castle_{k}.png\n"
    s += "press START\nwait 20\n"
    return s


def script_courses():
    """Pause screens of the courses. (A run of its own: the placeholders of the courses draw models that they don't load.)"""
    s = "boot LEVEL_CASTLE 0\nfast on\nwait 60\nexpect stars == 40\n"
    for name, level, course, area in COURSES:
        s += f"warp {level} 1 0x0A 1\nwait 100\npress A\nwait 60\npress START\nwait 30\nshot 2_pause_{name}.png\nexpect coursestars > 0\npress START\nwait 20\n"
    return s


def script_old():
    return START.format(n=3) + PLAY.format(stars=120) + "warp 39 1 0x0A 1\n" + WELCOME + """tpobj bhvStar 0
until level == 6 700
until action == 0x127 200
wait 120
press A
wait 60
press A
until action == 1 200
expect stars == 121
"""


OLD = "BOB WF JRB CCM BBH HMC LLL SSL DDD SL WDW TTM THI TTC RR BITDW BITFS BITS PSS COTMC TOTWC VCUTM WMOTR SA CAKE_END".split()


def old_file(folder):
    """Version 2, as the original wrote it. Rainbow Ride's cannon was in the byte of Bowser in the Dark World."""
    stars = {n: 0x7F if i < 15 else 1 for i, n in enumerate(OLD)}
    stars.update(BITDW=0x81, PSS=3, CAKE_END=0)
    d = dict(version=2, capLevel=0, capArea=0, capPos=dict(x=0, y=0, z=0), flags=0x1F10FCFF, courseStars=stars,
             courseCoinScores={n: 100 + i for i, n in enumerate(OLD[:15])}, shipSaveData=dict(features=dict(achievements=False, rando=False)))
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "save_0.json").write_text(json.dumps(d, indent=4))
    return d


BOWSER = """boot LEVEL_CASTLE 0
fast on
wait 40
expect stars == {stars}
warp LEVEL_BOWSER_3 1 0x0A 1
wait 400
press A
wait 60
press A
wait 60
press A
wait 60
press A
wait 60
until bhvBowser:0:action != 5 400
until bhvBowser:0:action != 6 400
wait 30
objaction bhvBowser 0 4
wait 200
tpobj bhvBowser 0 0 0 300
wait 5
aim 0 0
wait 6
stop
wait 90
shot 4_bowser_{stars}_a.png
press A
wait 60
shot 4_bowser_{stars}_b.png
press A
wait 60
shot 4_bowser_{stars}_c.png
"""


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    first = play("1_new", script_new())
    d = saved(first)
    check(total(d) == 40, f"40 stars in the file ({total(d)})")
    for name, *_ in COURSES:
        check(d["courseStars"][name] & 0x7F, f"star of {name} in the file ({d['courseStars'][name]:#x})")
    for name, bit in DOORS.items():
        check(d["flags"] & bit, f"{name} unlocked in the file")

    play("2_scores", START.format(n=2) + SCORES.format(n=2), first)
    again = play("2_again", script_again(), first)
    e = saved(again)
    play("2_courses", script_courses(), first)
    check(e["courseStars"] == d["courseStars"] and e["flags"] == d["flags"], "nothing lost by loading")

    old = OUT / "saves_old"
    o = old_file(old)
    check(total(o) == 120, "the old file has 120 stars")
    play("3_scores", START.format(n=3) + SCORES.format(n=3), old)
    n = saved(play("3_old", script_old(), old))
    # the cannon of a course is in the byte after it
    check(n["version"] == 3 and total(n) == 121, f"saved as version {n['version']} with {total(n)} stars")
    check(n["courseStars"]["TBT"] & 0x80 and n["courseStars"]["BITDW"] == 1, "Rainbow Ride's cannon has moved to the byte after Rainbow Ride")
    check(n["courseStars"]["TBT"] & 0x7F, "the new star is in Toybox Tumble")
    check(all(n["courseStars"][k] & 0x7F == o["courseStars"][k] & 0x7F for k in OLD), "all old stars are where they were")
    check(all(n["courseCoinScores"][k] >= v for k, v in o["courseCoinScores"].items()), "coin scores kept")
    check((n["flags"] & 0x1F10FCFF) == (o["flags"] & 0x1F10FCFF), f"keys, caps and doors kept ({n['flags']:#x})")

    # Bowser counts them: a word of his own only for all 155 (the action of the fight's end is set, not fought for)
    play("4_120", BOWSER.format(stars=120), old)
    everything = OUT / "saves_all"
    shutil.copytree(old, everything, dirs_exist_ok=True)
    a = dict(o, version=3, courseStars=dict(o["courseStars"], BITDW=1, **{c[0]: 0x7F for c in COURSES}))
    (everything / "save_0.json").write_text(json.dumps(a))
    check(total(a) == 155, "155 stars are all there are")
    play("4_155", BOWSER.format(stars=155), everything)

    print(f"{len(FAILED)} failed; pictures in {OUT}")
    sys.exit(bool(FAILED))


main()
