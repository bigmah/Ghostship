"""Midnight Carnival (course 19, `mnc`): a crooked fairground waltz in D minor for pipe organ and harpsichord.

    python3 expansion/music/mnc.py      writes src/audio/custom/mnc.inc.c

Form (3/4):  intro 6 | A 16 | A2 16 | B 16+1 beat | A3 8-1 beat | C 20 (runaway) | E 4 (power cut) | D 16 (midnight) | back to A
Motif: a note, its neighbour, the note again, then a big leap. With the lower neighbour it leaps up (A G# A | F), with the
upper one it falls (E F E | Bb). It comes back everywhere:
in A at walking pace, in C at double speed and a semitone higher each time, in D at half speed on a ghostly whistle.
"""
import random
from m64lib import *

s = Song(tempo=164, banks=["1D", "1E", "0D", "0E", "21", "14", "10", "0C", "1A", "18"], beats=3, volume=71,
         variation=["harp", "bass", "acc", "box", "pipes", "whis", "monk", "tri", "organ2"])     # SEQ_LEVEL_MNC | SEQ_VARIATION: the fair from behind a curtain, without drums and the big organ
ORG, HPS, FAIR, STR, ACC, BOX, MONK, PERC, ORCH, SYN = range(10)
s.instrument("organ",  0, bank=ORG,  vol=127, pan=60,  reverb=22, prio=10, vib=(38, 4, 24), release=34)
s.instrument("organ2", 1, bank=ORG,  vol=92,  pan=40,  reverb=22, prio=6, vib=(34, 4, 24), release=34)
s.instrument("harp",   0, bank=HPS,  vol=127, pan=86,  reverb=20, prio=8)
s.instrument("comp",   1, bank=HPS,  vol=100,  pan=44,  reverb=14, prio=5)
s.instrument("bass",   6, bank=FAIR, vol=112, pan=64,  reverb=6,  prio=9)
s.instrument("acc",    0, bank=ACC,  vol=74,  pan=92,  reverb=24, prio=4, vib=(30, 3, 30))
s.instrument("pizz",   3, bank=STR,  vol=127, pan=36,  reverb=18, prio=5, release=90)
s.instrument("box",    0, bank=BOX,  vol=100,  pan=78,  reverb=34, prio=6)
s.instrument("pipes",  0, bank=SYN,  vol=64,  pan=68,  reverb=22, prio=8, vib=(38, 4, 24), release=40)
s.instrument("drums",  bank=FAIR,    vol=124, reverb=8, prio=5, drums={"kick": 14, "rim": 16, "tamb": 33, "clave": 63, "lo": 21, "mid": 24, "hi": 27})
s.instrument("hat",   10, bank=FAIR, vol=112, pan=88,  reverb=8,  prio=2, release=90)
s.instrument("cym",   11, bank=FAIR, vol=84,  pan=76,  reverb=30, prio=4)
s.instrument("snare", 12, bank=FAIR, vol=122, pan=54,  reverb=14, prio=5, release=90)
s.instrument("tri",   13, bank=PERC, vol=74,  pan=100, reverb=30, prio=3)
s.instrument("timp",  10, bank=ORCH, vol=112, pan=70,  reverb=24, prio=6)
s.instrument("monk",   0, bank=MONK, vol=70,  pan=48,  reverb=50, prio=4)
s.instrument("whis",   4, bank=FAIR, vol=74,  pan=56,  reverb=44, prio=9, ch=8, vib=(36, 10, 30))      # shares the channel of the pipes: they never meet


# ---------------------------------------------------------------------------------------------------- helpers

EARLY = 5 / 48          # the second beat of a Viennese waltz comes a little early


def hits(tr, bar, chord, spec, base=0):
    """Chord hits in one bar: spec = [(beat, length in beats, velocity)], beat 1 (the second one) is played early."""
    for b, d, v in spec:
        e = EARLY if b == 1 else 0
        tr.voice(base).rewind(bar * 3 + b - e).chord(chord, d + e, v, .62 if d <= 1 else .85)


def double(sec, src, dst, vel=1.0):
    """Copies the notes of one instrument to another, like drawing a second organ stop."""
    x, y = sec[src], sec[dst]
    for v, w in zip(x.v, y.v):
        w.ev += [[t, d, p, max(20, int(vv * vel)), g, sl] for t, d, p, vv, g, sl in v.ev]


def broken(tr, bar, chord):
    """The same chord, rolled out: low, middle, then the upper two."""
    lo, *hi = chord.split()
    tr.voice(0).rewind(bar * 3 + 1 - EARLY).note(lo, .5 + EARLY, 80, .7)
    tr.voice(0).rewind(bar * 3 + 1.5).note(hi[0], .5, 66, .7)
    tr.voice(0).rewind(bar * 3 + 2).chord(hi, .75, 76, .62)


PAH = [(1, .75, 84), (2, .75, 72)]
PAH_SKIP = [(1, .75, 86)]
PAH_TRIP = [(1, .75, 84), (2, .5, 70), (2.5, .5, 58)]


def waltz(tr, chords, patterns=None, bar0=0):
    for i, c in enumerate(chords):
        if (patterns or {}).get(i) == "broken":
            broken(tr, bar0 + i, c)
        elif c:
            hits(tr, bar0 + i, c.split(), (patterns or {}).get(i, PAH))


def humanize(sec, seed, loose):
    """Small deviations in time (ticks of 1/48 beat) and velocity: the original's tracks were played in, not drawn."""
    rnd = random.Random(seed)
    for nm, tr in sec.tr.items():
        t_dev, v_dev = loose.get(nm, (1, 3))
        shift = {}
        for v in tr.v:
            v.ev.sort(key=lambda e: e[0])
            for i, e in enumerate(v.ev):
                t0 = e[0]
                if t0 not in shift:
                    shift[t0] = (rnd.randint(-t_dev, t_dev), rnd.randint(-v_dev, v_dev))
                dt, dv = shift[t0]
                if t0 % sec.bar == 0:
                    dt = 0          # downbeats stay put
                prev = v.ev[i - 1][0] + v.ev[i - 1][1] if i else 0
                end = e[0] + e[1]
                e[0] = max(prev if i and prev <= t0 + dt else max(t0, prev), t0 + dt, 0)
                e[1] = max(2, end - e[0])
                e[3] = max(20, min(127, e[3] + dv))


def shape(sec, *names):
    """Phrasing of a melody: high notes and downbeats lean in, the quick neighbour notes duck."""
    for nm in names:
        for v in sec[nm].v:
            for e in v.ev:
                w = (e[2] - 74) * .7 + (4 if e[0] % 144 == 0 else 0) - (12 if e[1] <= 24 and e[0] % 48 else 0)
                e[3] = int(max(40, min(127, e[3] + max(-16, min(12, w)))))


def glide(tr, ticks=16, leap=6):
    """Slides into every big leap, like a whistle or a saw."""
    last = None
    for e in tr.v[0].ev:
        if last and abs(e[2] - last) >= leap:
            e[5] = (0x81, last, int(256 * ticks / e[1]))
        last = e[2]


LOOSE = {"organ": (1, 3), "organ2": (1, 3), "harp": (1, 5), "comp": (2, 5), "bass": (1, 4), "pizz": (2, 5), "box": (2, 6), "whis": (0, 2), "pipes": (1, 3),
         "acc": (1, 2), "monk": (0, 0), "drums": (1, 6), "hat": (1, 8), "snare": (1, 6), "tri": (1, 4), "cym": (0, 0), "timp": (0, 3)}


# ---------------------------------------------------------------------------------------------------- melody and harmony

THEME_1 = "A4/4. G#4/8 A4/4 | F5/2 r/4 | E5/4. F5/8 E5/4 | Bb4/2 r/4 | A4/4. G#4/8 A4/4 | D5/4 C#5 C5 | B4/4. A#4/8 B4/4 | E5/2 r/4 |"
THEME_2 = "A4/4. G#4/8 A4/4 | F5/2 r/4 | G5/4. Ab5/8 G5/4 | C#5/2 r/4 | F5/2 E5/2 Eb5/2 | D5/4 C#5 E5 | D5/2 r/4 |"

CH_1 = ["A3 D4 F4", "A3 D4 F4", "A3 C#4 G4", "Bb3 C#4 G4", "A3 D4 F4", "A3 F4", "G#3 D4 E4", "G3 C#4 E4"]
CH_2 = ["A3 D4 F4", "Bb3 D4 F4", "Bb3 D4 G4", "A3 C#4 G4", None, None, "G3 C#4 E4", None]
HEMI = [(0, "A3 D4 F4"), (2, "A3 C#4 G4"), (4, "A3 C4 F#4")]       # three slow beats across two bars: Dm, A7/C#, D7b9/C

BASS_1 = ("D2/4. F2/8 r/4 | F2/4 r/4. D#2/8 | E2/4. A2/8 r/4 | G2/4 r/4. F#2/8 | "
          "F2/4. D2/8 r/4 | D2/4 r/4. C2/8 | B1/4. E2/8 r/4 | A1/4 r/4. C#2/8 |")
BASS_2 = ("D2/4. F2/8 r/4 | Bb1/4 r/4. F#2/8 | G2/4. D2/8 r/4 | A1/4 r/4. C#2/8 | "
          "D2/2 C#2/2 C2/2 | Bb1/4 A1 r | D2/4 r/4. A1/8 |")


def hemiola(tr, bar, vel=84):
    for b, c in HEMI:
        tr.voice(0).rewind(bar * 3 + b).chord(c.split(), 1.5, vel, .6)


# ---------------------------------------------------------------------------------------------------- intro: the bellows fill, the crank turns

i = s.section("intro", 6)
i["organ"].play("v104 g96 [D4 A4]/1+4 r/4 |")
i["organ"].ramp("vol", 0, 3, 40, 120, 14).ramp("bend", 0, 2.6, -90, 0, 26)
i["drums"].voice(0).play("v76 g60 rim/4 r/4 rim/8 r/8 | rim/8 r/8 rim/8 rim rim rim |")
i["timp"].play("v104 D2/2. | v90 A1/4 r/2 |")
i["cym"].play("v70 C#3/1 r/2 |")
i["harp"].voice(0).rewind(4).play("v100 g80 A5/8 G#5 G5 F#5 | F5/4 r/2 | r/4. A5/8 G#5 A5 | r/2. | r/4. E5/8 F5 E5 |")
waltz(i["comp"], ["A3 D4 F4", "A3 C#4 F4", "A3 C4 F4", "G3 C#4 E4"], {3: PAH_TRIP}, bar0=2)
i["bass"].rewind(6).play("v100 g75 D2/4. A2/8 r/4 | D2/4 r/4. A2/8 | D2/4. A2/8 r/4 | A1/4 r/4. C#2/8 |")
i["tri"].rewind(6).play("v70 A5/2. | r/2. | A5/2. | r/2. |")

# ---------------------------------------------------------------------------------------------------- A: organ over a limping bass

a = s.section("A", 16)
a.set_tempo(0, 164)
a["organ"].play("v110 g90 " + THEME_1 + " " + THEME_2)
waltz(a["comp"], CH_1, {1: "broken", 3: PAH_SKIP, 5: PAH_SKIP, 7: PAH_TRIP})
waltz(a["comp"], CH_2[:4], {1: "broken", 3: PAH_SKIP}, bar0=8)
hemiola(a["comp"], 12)
hits(a["comp"], 14, "G3 C#4 G4".split(), [(1, .75, 80), (2, .75, 72)])
hits(a["comp"], 15, "A3 D4 F4".split(), [(0, 1, 80)])
a["bass"].play("v100 g75 " + BASS_1 + " " + BASS_2)
a["drums"].voice(0).grid("clave", "...x.. .....x" * 6 + "...... ...... ...... .....x", "8", 72)
a["drums"].voice(1).grid("kick", "x..... x....." * 6 + "x...x. ..x... xx.... x.....", "8", 88)
a["tri"].grid("A5", "x..... ......" * 8, "8", 66)

# ---------------------------------------------------------------------------------------------------- A2: the harpsichord answers in the rests

b = s.section("A2", 16)
b["organ"].play("v112 g90 " + THEME_1 + " " + THEME_2)
b["organ2"].rewind(24).play("v84 g90 F4/4. E4/8 F4/4 | D5/2 r/4 | Bb4/4. C5/8 Bb4/4 | G4/2 r/4 | A4/2 G4/2 F#4/2 | G4/4 G4 G4 | F4/2 r/4 |")
b["harp"].play("v98 g70 r/2. | r/4 D6/8 C#6 C6 B5 | Bb5/4 r/2 | r/4 G5/8 F#5 F5 E5 | F5/4 r/2 | r/2. | r/2. | r/4 A5/8 Bb5 B5 C#6 | "
               "D6/4 r/2 | r/4 D6/8 C#6 C6 B5 | Bb5/4 r/2 | r/4 E6/8 Eb6 D6 C#6 | D6/4 r/2 | r/2. | r/2. | r/4 D5/8 F5 A5 D6 |")
waltz(b["pizz"], CH_1, {2: "broken", 3: PAH_SKIP, 6: "broken"})
waltz(b["pizz"], CH_2[:4], {2: "broken", 3: PAH_SKIP}, bar0=8)
hemiola(b["pizz"], 12, 92)
hits(b["pizz"], 14, "G3 C#4 G4".split(), [(1, .75, 84), (2, .75, 76)])
hits(b["pizz"], 15, "A3 D4 F4".split(), [(0, 1, 88)])
b["bass"].play("v104 g75 " + BASS_1 + " " + BASS_2)
b["drums"].voice(0).grid("clave", "...x.. .....x" * 6 + "...... ...... ...... .....x", "8", 72)
b["drums"].voice(1).grid("kick", "x..... x....." * 6 + "x...x. ..x... xx.... x.....", "8", 94)
b["drums"].voice(2).grid("tamb", "..x.o. ..x..." * 6 + "x...x. ..x... ..x.x. x.....", "8", 72)
b["tri"].grid("A5", "x..... ......" * 8, "8", 66)

# ---------------------------------------------------------------------------------------------------- B: hall of mirrors, F major that keeps slipping

c = s.section("B", 49, beats=1)
c.set_tempo(0, 156)
c["harp"].set(0, "pan", 70)
c["harp"].play("v112 g85 C5/4 F5 A5/8 G#5 | A5/4 C5 r | D5/4 F5 Bb5/8 A5 | Bb5/4 Db5 r | C6/4 B5 Bb5 | A5/2 D5/4 | G5/4. F#5/8 G5/4 | E5/4 C5 r | "
               "C5/4 F5/8 G5 A5 G#5 | A5/4 C5 r | Db5/4 F5 Ab5/8 G5 | Ab5/4 Db5 r | G5/4. F5/8 E5/4 | Bb5/4. A5/8 G5/4 | F5/4 E5 r | C#5/4 r/2. |")
c["harp"].voice(1).rewind(12).play("v84 A5/4 G#5 G5 | F#5/2 r/4 |").rewind(36).play("E5/4. D5/8 C#5/4 | G5/4. F5/8 E5/4 | D5/4 C#5 r | A4/4 r/2. |")
c["organ2"].set(0, "vol", 118).play("v100 g60 r/2. | r/4. A4/8 F4 r/8 | r/2. | r/4. Bb4/8 F4 r/8 | r/2. | r/2. | r/2. | r/4. G4/8 E4 r/8 | "
                 "r/2. | r/4. A4/8 F4 r/8 | r/2. | r/4. Ab4/8 F4 r/8 | r/2. | r/2. | r/2. | r/4. g80 E4/8 F4 F#4 G4 G#4 |")
for k, p in [(8, "A3 C4 F4"), (9, "C4 F4"), (10, "Ab3 Db4 F4"), (11, "Db4 F4"), (12, "Bb3 E4"), (13, "C#4 G4"), (14, "A3 C#4")]:
    hits(c["pizz"], k, p.split(), PAH if k % 2 == 0 else PAH_SKIP)
PAD = ["A3 F4", "A3 F4", "Bb3 F4", "Bb3 Db4", "F4", "F#4 A4", "G4 Bb4", "E4 G4", "A3 F4", "A3 F4", "Ab3 F4", "Ab3 Db4", "Bb3 E4", "C#4 G4", "D4 F4", "C#4 E4"]
for k, p in enumerate(PAD):
    if k == 14:                     # the cadence: six-four, then the dominant, together with the harpsichord
        c["acc"].voice(0).rewind(k * 3).chord(p.split(), 1, 78, .98).chord(["C#4", "E4"], 2, 74, .94)
    else:
        c["acc"].voice(0).rewind(k * 3).chord(p.split(), 3, 78, .94)
for k in range(8):
    c["acc"].ramp("vol", k * 6, k * 6 + 3, 46, 76, 6).ramp("vol", k * 6 + 3.5, k * 6 + 6, 74, 48, 5)
c["bass"].play("v98 g80 F2/2 C3/4 | F2/2 A2/4 | Bb2/2 F2/4 | Bb2/2 G2/4 | A2/2 G2/4 | F#2/2 A2/4 | G2/2 D2/4 | C2/2 E2/4 | "
               "F2/2 C3/4 | F2/2 A2/4 | Db2/2 Ab2/4 | Db2/2 F2/4 | E2/2 Bb2/4 | A2/2 E2/4 | A1/2 A2/4 | A1/2 r/2 |")
c["tri"].grid("G5", ("..x " * 16) + ".", "4", 60)
c["drums"].voice(0).grid("tamb", ("x.. " * 15) + "....", "4", 52)

# ---------------------------------------------------------------------------------------------------- A3: everybody, and one beat too short

d = s.section("A3", 23, beats=1)
d.set_tempo(0, 168)
d["organ"].play("v116 g90 " + THEME_2.replace("D5/2 r/4 |", "D5/2 |").replace(" |", ""))
d["organ2"].play("v90 g90 F4/4. E4/8 F4/4 D5/2 r/4 Bb4/4. C5/8 Bb4/4 G4/2 r/4 A4/2 G4/2 F#4/2 G4/4 G4 G4 F4/2")
d["box"].play("v84 g90 A5/4. G#5/8 A5/4 F6/2 r/4 G6/4. Ab6/8 G6/4 C#6/2 r/4 F6/2 E6/2 Eb6/2 D6/4 C#6 E6 D6/2")
for tr in (d["comp"],):
    waltz(tr, CH_2[:4])
    hemiola(tr, 4, 92)
    hits(tr, 6, "G3 C#4 G4".split(), [(1, .75, 88), (2, .75, 80)])
    hits(tr, 7, "A3 D4 F4".split(), [(0, 1, 92)])
d["bass"].play("v108 g75 D2/4. F2/8 r/4 Bb1/4 r/4. F#2/8 G2/4. D2/8 r/4 A1/4 r/4. C#2/8 D2/2 C#2/2 C2/2 Bb1/4 A1 r D2/4 A1/4")
d["timp"].play("v90 D2/2. Bb1/2. G2/2. A1/2. D2/2 C#2/2 C2/2 Bb1/4 A1 A1 D2/2")
d["snare"].grid("Eb2", "..x.x. ..x.x. ..x.x. ..x.xx x...x. ..x... ..x.x. x.xx", "8", 84)
d["drums"].voice(0).grid("kick", "x..... x..... x..... x..... x...x. ..x... xx.... x...", "8", 98)
d["cym"].grid("C#3", "x...........x......x...", "4", 74)

# ---------------------------------------------------------------------------------------------------- C: the carousel runs away, up a semitone every four bars

e = s.section("C", 20)
for k, bpm in enumerate([174, 178, 182, 186, 191, 196, 201, 206, 211, 216, 221, 226, 231, 236, 240, 244, 247, 249, 251, 253]):
    e.set_tempo(k * 3, bpm)
RUN = "A4/8 G#4 A4 F5/4. | E5/8 F5 E5 Bb4/4. | A4/8 G#4 A4 D5 C#5 C5 | B4/8 A#4 B4 F5/4. |"
RUN_LOW = "F4/8 E4 F4 D5/4. | C#5/8 D5 C#5 G4/4. | F4/8 E4 F4 A4/4. | G#4/8 G4 G#4 D5/4. |"
RUN_2 = "A4/8 G#4 A4 F5/4. | G5/8 Ab5 G5 C#5/4. | F5/4 E5 Eb5 | D5/8 C#5 E5 D5/4. |"
e["organ"].play("v110 g78 o0 " + RUN + " r/1+2 r/1+2 o+2 v113 " + RUN + " o+3 v117 " + RUN_2 +
                " o0 v117 D5/8 C#5 D5 Ab5 G5 Ab5 | D5/8 C#5 D5 Ab5 G5 Ab5 | F5/8 E5 F5 B5 A#5 B5 | F5/8 E5 F5 B5 A#5 B5 |")
e["harp"].set(0, "pan", 76)
e["harp"].rewind(12).play("v124 g78 o+1 " + RUN + " o+2 v98 " + RUN_LOW + " o0 v104 r/2. | r/2. | C6/4 Bb5 A5 | Bb5/8 G5 Bb5 Ab5/4. |"
                          " r/4. F5/8 E5 F5 | r/4. F5/8 E5 F5 | r/4. Ab5/8 G5 Ab5 | r/4. Ab5/8 G5 Ab5 |")
RCH = ["A3 D4 F4", "A3 C#4 G4", "A3 D4 F4", None]
RBASS = [("D2", "A2"), ("E2", "A2"), ("F2", "D2"), ("E2", "Bb1")]
for ph in range(4):
    for k in range(4):
        q = ph * 4 + k
        up = lambda t: [midi(x) + ph for x in t.split()]
        if ph < 3:
            tr = e["pizz"] if ph % 2 == 0 else e["comp"]
            if RCH[k]:
                hits(tr, q, up(RCH[k]), [(1, .75, 88), (2, .75, 78)])
            else:
                tr.voice(0).rewind(q * 3).chord(up("G#3 D4 E4"), 1.5, 88, .6).chord(up("Ab3 D4 F4"), 1.5, 92, .6)
            lo, hi = up(RBASS[k][0])[0], up(RBASS[k][1])[0]
            if k == 3:
                e["bass"].note(lo, 1.5, 104, .7).note(hi, 1.5, 108, .7)
            else:
                e["bass"].note(lo, 1.5, 104, .7).note(hi, .5, 92, .6).rest(1)
        else:
            if k < 2:
                hits(e["pizz"], q, up(["A3 D4 F4", "Bb3 D4 G4"][k]), [(1, .75, 92)] + ([(2, .75, 84)] if k == 0 else []))
                if k == 1:
                    e["pizz"].voice(0).rewind(q * 3 + 2).chord(up("A3 C#4 G4"), .75, 88, .6)
            elif k == 2:
                for j, t in enumerate(["A3 D4 F4", "A3 C#4 G4", "A3 C4 F#4"]):
                    e["pizz"].voice(0).rewind(q * 3 + j).chord(up(t), 1, 92, .6)
            else:
                e["pizz"].voice(0).rewind(q * 3).chord(up("Bb3 D4 G4"), .5, 90, .7).chord(up("A3 C#4 G4"), 1, 90, .5).chord(up("A3 D4 F4"), 1.5, 94, .5)
e["bass"].play("v110 g70 o+3 D2/4. A2/8 r/4 | G2/4. A2/8 r/4 | D2/4 C#2 C2 | Bb1/8 A1/4 D2/4. | o0 v112 g80 B1/4. F2/8 r/4 | B1/4. F2/8 r/4 | B1/4 D2 F2 | Ab2/4 F2 D2 |")
for k in range(16, 20):
    hits(e["pizz"], k, ("B3 F4" if k < 18 else "D4 Ab4").split(), [(1, .75, 90), (2, .75, 90)])
e["organ2"].rewind(12).play("v84 g60 o+1 F4/4 r/2 | G4/4 r/2 | F4/4 r/2 | D4/4. F4/4. | o+2 g85 F4/2. | G4/2. | F4/2. | D4/4. F4/4. |"
                            " o+3 F4/2. | Bb4/4. G4 | A4/4 G4 F#4 | G4/4. F4 | o0 v92 [F4 Ab4]/2.~ [F4 Ab4]/2. | [Ab4 B4]/2.~ [Ab4 B4]/2. |")
e["drums"].voice(0).grid("kick", "x..... x..... x..... x..x.. " * 4 + "x..x.. x..x.. x.x.x. x.x.x.", "8", 104)
e["hat"].rewind(24).grid("F#2", "x.xxx." * 8 + "xxxxxx" * 4, "8", 78)
e["snare"].rewind(12).grid("Eb2", "..x.x. ..x.x. ..x.x. x..x.." * 3 + "..x.x. ..x.x. xxxxxx xxxxxx", "8", 90)
e["snare"].ramp("vol", 12, 48, 84, 112, 6).ramp("vol", 54, 60, 90, 122, 8)
e["timp"].rewind(48).play("v84 B1/2. | B1/2. | v92 B1/4 B1 B1 | v104 B1/8 B1 B1 B1 B1 B1 |")
e["cym"].rewind(36).grid("C#3", "x........... x...........", "4", 78)

# ---------------------------------------------------------------------------------------------------- E: somebody pulls the plug

f = s.section("E", 4)
for k, bpm in enumerate([200, 186, 172, 160, 150, 141, 133, 126, 120, 115, 111, 108]):
    f.set_tempo(k, bpm)
f["organ"].play("v94 g97 [B4 D5 F5 Ab5]/2.~ [B4 D5 F5 Ab5]/2.~ [B4 D5 F5 Ab5]/2. |")      # slides down 11 semitones into D7b9
f["organ"].ramp("bend", 1.5, 8.2, 0, -116, 58).ramp("vol", 2, 9, 104, 26, 26)
f["cym"].play("v96 C#3/2. |")
f["timp"].play("v98 B1/2. |")
f["bass"].play("v112 B1/2 r/4 | r/2. | r/2. | v84 D2/2. |")
f["drums"].voice(0).grid("lo", "x", "4", 100).rewind(1).grid("rim", ".xxxxxx x.x.x..x..", "8", 70)

# ---------------------------------------------------------------------------------------------------- D: midnight, the motif at half speed

g = s.section("D", 16)
for b, bpm in [(0, 112), (36, 116), (38, 122), (40, 129), (42, 136), (44, 144), (45, 150), (46, 155), (47, 160)]:
    g.set_tempo(b, bpm)
g["whis"].play("v92 g97 D5/1 C#5/4 D5 | Bb5/2. | A5/2 r/4 | G5/1 Ab5/4 G5 | C#5/2. | D5/2 r/4 | F5/1 F#5/4 F5 | B4/2. | C5/2 r/4 | Eb5/4. E5/8 Eb5/4 | A4/2. | r/2. | r/2. |")
g["box"].play("v104 g95 r/4 D6/8 G6 Bb6/4 | A6/4 G6/2 | r/2. | r/8 C7 A6 F#6 D6/4 | r/4 D6/8 G6 Bb6/4 | A6/4 Bb6/2 | r/2. | r/8 A6 F6 D6 r/4 | "
              "r/4 F6/8 A6 D7/4 | C7/4 B6/2 | r/2 G6/4 | r/8 G6 Eb6 C6 r/4 | r/4 Eb6/8 G6 C7/4 | r/4 C#6/8 Eb6 G6/4 | r/2. | r/2. |")
MCH = ["G3 D4", "G3 D4", "G3 Eb4", "F#3 D4", "G3 D4", "E3 Bb3", "G3 C#4", "F3 D4", "F3 D4", "F3 B3", "G3 D4", "G3 Eb4", "G3 Eb4", "G3 Eb4", "G3 C#4", "E3 C#4"]
k = 0
while k < 16:                       # one breath per harmony, at most two bars long
    n = 2 if MCH[k:k + 2] == [MCH[k]] * 2 else 1
    g["monk"].voice(0).rewind(k * 3).chord(MCH[k].split(), 3 * n, 76, .95)
    k += n
g["bass"].play("v88 g90 G2/2. | r/2 D2/4 | Eb2/2. | F#2/2. | G2/2. | E2/2 Bb1/4 | A1/2. | D2/2 C2/4 | F2/2. | G2/2 F2/4 | G2/2. | C2/2 G2/4 | C2/2. | A1/2. | A1/4. E2/8 r/4 | A1/4 r/4. C#2/8 |")
hits(g["comp"], 14, "G3 C#4 E4".split(), [(1, .75, 66), (2, .75, 60)])
hits(g["comp"], 15, "G3 C#4 E4".split(), [(1, .75, 76), (2, .5, 74), (2.5, .5, 78)])
g["organ2"].rewind(42).play("v108 g97 [E4 G4]/1+4 r/4 |")        # the bellows fill again, as in the intro
g["organ2"].ramp("vol", 42, 46, 24, 112, 16).ramp("bend", 42, 45.5, -80, 0, 28)
g["timp"].rewind(45).play("v72 A1/4 v84 A1 v96 A1 |")
g["drums"].voice(0).grid("clave", "x..... ......" * 6 + "x..x.. x..x.. x.x.x. x.xxxx", "8", 60)
g["tri"].grid("A5", ("x....." + "......") * 7, "8", 56)

for nm in ("A", "A2", "A3", "C"):
    shape(s.sec[nm], "organ")
    double(s.sec[nm], "organ", "pipes")
for nm in ("A2", "B", "C"):
    shape(s.sec[nm], "harp")
shape(s.sec["D"], "whis", "box")
glide(s.sec["D"]["whis"])
ORDER = ["intro", "A", "A2", "B", "A3", "C", "E", "D"]
for n, nm in enumerate(ORDER):
    humanize(s.sec[nm], 1900 + n, LOOSE)
s.play(*ORDER, loop="A")

if __name__ == "__main__":
    export(s, "mnc")          # writes src/audio/custom/mnc.inc.c; `check.py mnc` measures it
