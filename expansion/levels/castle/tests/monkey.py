#!/usr/bin/env python3
"""Mario runs, jumps, kicks and dives at random through every room of the wing, and nothing may give way.

    python3 expansion/levels/castle/tests/monkey.py [folder] [--runs 4] [--first 0] [--rooms gallery,balcony]

A run is about 70 moves. Reported as FAIL: Mario outside of his room, in the next room without a door, over no floor, squashed for 10 frames or more, a life lost, a crash.
Reported as CAMERA (look at it, no failure): the camera outside of the room for a second or more.
The same number gives the same run: <folder>/<room>_<number>.txt can be played again with run.py.
"""
import argparse
import collections
import math
import pathlib
import random
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor

ROOT = pathlib.Path(__file__).resolve().parents[4]
# area, node to come in by, places to start from
STARTS = {
    "gallery": (4, 0x00, [(0, 0, 1500), (300, 0, 0), (-300, 0, -1500), (0, 0, -2200)]),
    "nursery": (4, 0x1F, [(1200, 0, 850), (1900, 0, 300), (2800, 60, 850), (1902, 440, 96), (2900, 440, 1604), (2200, 0, 1400)]),
    "nursery_den": (4, 0x1F, [(3500, 440, 850), (3600, 440, 1500), (3500, 440, 200)]),
    "conservatory": (4, 0x20, [(0, 0, -2800), (800, 0, -3400), (-800, 0, -4800), (0, 0, -4900), (-830, 260, -3130), (0, 660, -3230), (0, 130, -3480)]),
    "kitchen": (4, 0x21, [(950, 10, -950), (1500, 0, -600), (2300, -90, -900), (1490, 60, -1330), (1490, 400, -1330), (1490, 700, -1330), (2240, 370, -1430)]),
    "observatory": (5, 0x00, [(0, 0, 1000), (600, 0, -600), (-700, 0, 0), (460, 520, 370), (1100, 920, 130)]),
    "balcony": (5, 0x00, [(1200, 920, 60), (1500, 920, -100), (1170, 660, 675), (1170, 660, -675), (-1170, 660, 675), (-1170, 660, -675), (850, 740, 210)]),
    "cellar": (6, 0x00, [(0, 0, 1100), (0, 0, -400), (700, 0, -600), (-700, 0, 900), (-760, 0, -300), (850, 0, 1100)]),
    "cellar_den": (6, 0x00, [(-1400, 0, 560), (-1250, 0, 470)]),
}
MIDDLE = {"nursery": (1900, 850), "nursery_den": (3640, 850), "conservatory": (0, -3950), "kitchen": (1900, -950), "cellar_den": (-1450, 480)}
DOORS = {0x1320, 0x1321, 0x1322, 0x132E, 0x132F, 0x1331}  # pulling, pushing, coming out of a door, key and star doors
STATE = re.compile(r"frame=(\d+) level=(\d+) area=(\d+).*?pos=\((-?\d+),(-?\d+),(-?\d+)\).*?action=0x(\w+) floorY=(-?\d+).*? room=(\d+).*?lives=(-?\d+).*?cam=\((-?\d+),(-?\d+),(-?\d+)\)")


def script(room, number, moves=70):
    r = random.Random(f"{room} {number}")
    area, node, places = STARTS[room]
    s = ["boot LEVEL_CASTLE 0", "fast on", "wait 30", "stars 40", "flags 0x80E00000", "god on", "trace 2"]
    for _ in range(moves // 10):
        x, y, z = r.choice(places)
        cx, cz = MIDDLE.get(room, (0, 0))  # his back to the middle of the room, or the camera starts behind the wall
        s += ["stop", "echo NEXT PLACE", f"warp LEVEL_CASTLE {area} {node}", f"tp {x} {y} {z} {round(math.degrees(math.atan2(x - cx, z - cz)))}", "wait 3", "echo HERE"]
        for _ in range(10):
            d, m = r.randrange(360), r.random()
            if m < .2:
                s += [f"dir {d}", f"wait {r.randrange(10, 50)}"]
            elif m < .35:  # long jump
                s += [f"dir {d}", f"wait {r.randrange(8, 25)}", "hold Z", "wait 2", "press A 4", "wait 25", "release Z"]
            elif m < .5:  # triple jump
                s += [f"dir {d}", "wait 12"] + [c for w in (24, 30, 44) for c in ("press A 14", f"wait {w}")]
            elif m < .62:  # side flip and kick
                s += [f"dir {d}", "wait 12", f"dir {(d + 180) % 360}", "wait 3", "press A 14", "wait 25", "press A 10", "wait 20"]
            elif m < .72:  # backflip
                s += ["stop", "hold Z", "wait 8", "press A 14", "wait 8", "release Z", f"dir {d}", "wait 30", "press A 8", "wait 15"]
            elif m < .82:  # dive
                s += [f"dir {d}", "wait 10", "press A 14", "wait 8", "press B", "wait 25"]
            elif m < .92:  # wall kicks
                s += [f"dir {d}", "press A 14"] + ["wait 9", "press A 8"] * 4 + ["wait 10"]
            else:  # ground pound
                s += [f"dir {d}", "press A 14", "wait 9", "press Z", "wait 25"]
    return "\n".join(s + ["stop", "state"]) + "\n"


def depth(area, room, x, z, mario_x):
    """How far a point lies outside of the room; 0 where it's allowed to be: doorways, the dens, behind the paintings."""
    if area == 4:
        x0, x1, z0, z1 = {1: (-700, 700, -2500, 2400), 2: (802, 3002, 0, 1700), 3: (-1300, 1300, -5300, -2602), 4: (802, 3002, -1800, -100)}.get(room, (-1e5, 1e5, -1e5, 1e5))
        if room == 2 and mario_x > 3002:
            x1 = 3860
        return max(x0 - x, x - x1, z0 - z, z - z1, 0)
    if area == 5:
        return max(0, max(x * math.sin(math.radians(a)) + z * math.cos(math.radians(a)) for a in range(0, 360, 30)) - 1400)
    return max((-1700 if mario_x < -1100 else -1100) - x, x - 1100, -1500 - z, z - 1500, 0)


def way_on(area, room, x, y, z):
    """Behind the walls, but with a floor of its own: paintings, doors, the balcony."""
    if area == 4:
        return {1: abs(x) < 80 or x > 690 and min(abs(z - 850), abs(z + 950)) < 80, 2: x > 2995 and 500 < z < 1200 or x < 810 and abs(z - 850) < 90 and y < 200, 3: abs(x) < 320, 4: x > 2995 and abs(z + 950) < 320 or x < 810 and abs(z + 950) < 90 and y < 200}.get(room, True)
    if area == 5:
        return x > 1390 and abs(z) < 190 and y > 900 or abs(x) < 320
    return abs(x) < 320 or x < -1090 and 380 < z < 560


def judge(log):
    """Returns what went wrong and where the camera got lost."""
    bad, lost, lives, squashed, out, frames = [], [], None, 0, None, 0
    last = None
    was, door_at, placed = None, -100, False  # room and frame before, last frame at a door, whether he's where the script put him
    for line in log.splitlines():
        if line.startswith("ECHO"):
            was, placed = None, "HERE" in line
        m = STATE.search(line) if line.startswith("TRACE") else None
        if not m:
            continue
        frame, level, area, x, y, z = map(int, m.groups()[:6])
        action, floor, room, n = int(m[7], 16), int(m[8]), int(m[9]), int(m[10])
        cam = tuple(map(int, m.groups()[10:13]))
        last = level
        if level != 6 or area < 4:
            lives, out, squashed, was = None if level == 6 else lives, None, 0, None
            continue
        frames += 1
        if action in DOORS:
            door_at = frame
        if area == 4 and placed and room == 0:
            pass  # on something that moves: the train, a toy
        elif area == 4 and placed:
            if was is not None and room != was and frame - door_at > 20:
                bad.append(f"from room {was} into room {room} without a door, frame {frame} ({x}, {y}, {z})")
            was = room
        else:
            was = None
        where = f"frame {frame} ({x}, {y}, {z})"
        if lives is not None and n < lives:
            bad.append(f"life lost, {where}")
        lives = n
        if floor < -1000 and (not bad or "no floor" not in bad[-1]):
            bad.append(f"over no floor, {where}")
        d = depth(area, room, x, z, x)
        if d > 36 and not way_on(area, room, x, y, z):  # the panes stand up to 40 behind the wall
            if not bad or "outside" not in bad[-1]:
                bad.append(f"outside of the room by {d:.0f}, {where}")
        squashed = squashed + 1 if action == 0x00020339 else 0
        if squashed == 5:
            bad.append(f"squashed, {where}")
        d = depth(area, room, cam[0], cam[2], x)
        den = area == 6 and x < -1000 or area == 4 and x > 3002
        door = area == 4 and 700 < x < 1000 or room == 3 and z > -2900  # it comes after him from the other room
        if d > 25 and not den and not door:
            out = out or [frame, 0, where, cam]
            out[1] = frame - out[0]
        else:
            if out and out[1] >= 30:
                lost.append(f"{out[1]} frames from {out[2]}, camera {out[3]}")
            out = None
    return bad, lost, frames, last


def run(job):
    room, number, folder = job
    f = folder / f"{room}_{number}.txt"
    f.write_text(script(room, number))
    p = subprocess.run([sys.executable, str(ROOT / "tools/harness/run.py"), str(f), "--out", str(folder), "--timeout", "240"], capture_output=True, text=True)
    f.with_suffix(".log").write_text(p.stdout + p.stderr)
    bad, lost, frames, last = judge(p.stdout)
    if p.returncode and last in (None, 6):  # a crash inside of a course is that course's business
        bad.append(f"exit code {p.returncode}")
    return room, number, bad, lost, frames, "" if p.returncode in (0, 3) or bad else f" (exit code {p.returncode} in level {last})"


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", nargs="?")
    ap.add_argument("--runs", type=int, default=4)
    ap.add_argument("--first", type=int, default=0)
    ap.add_argument("--rooms", default=",".join(STARTS))
    a = ap.parse_args()
    folder = pathlib.Path(a.folder or tempfile.mkdtemp(prefix="castle-monkey-")).resolve()
    folder.mkdir(parents=True, exist_ok=True)
    jobs = [(r, n, folder) for r in a.rooms.split(",") for n in range(a.first, a.first + a.runs)]
    total, failed = collections.Counter(), 0
    with ThreadPoolExecutor(2) as pool:
        for room, number, bad, lost, frames, note in pool.map(run, jobs):
            total[room] += frames
            failed += bool(bad)
            print(f"{'FAIL' if bad else 'PASS'} {room} {number}: {frames * 2} frames{note}")
            for b in bad[:6]:
                print("     " + b)
            for c in lost[:6]:
                print("     CAMERA outside for " + c)
            sys.stdout.flush()
    print(f"{failed} of {len(jobs)} runs failed; {sum(total.values()) * 2} frames in all, pictures of a run: add `shot` lines to its script in {folder}")
    sys.exit(1 if failed else 0)
