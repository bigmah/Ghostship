"""Starlight Orrery (course 20): slow, wide, glittering. Original composition for the game's own instruments.

Form   intro 4 | A 8 | A2 8 | B 8 | C 8 | A3 10 bars, back to A. 88 bpm, 4/4.
Keys   A: C major that never touches a C chord in root position (it floats on F and G); B: Ab lydian; C: A lydian (E major); A3: back in C.
       The keys lie a major third apart, so the harmony goes round like one of the planets.
Motif  step down, then a falling fifth, long: E5. D5 G4. Then a run up that overshoots and sighs: A4 B4 E5 C5. B4.
       B turns it upside down in slow notes, C starts it one beat late, and the last phrase of A3 plays it at half speed.
C      three "planets": the music box plays every 3 eighths, bass and pizzicato every 4, vibraphone every 5. They meet on the first beat of A3.
"""
from m64lib import *

def play(tr, text):
    """Track.play with free spacing around bar lines and ties across them"""
    toks = re.findall(r"\[[^\]]*\][^\s|]*|\||[^\s|]+", text); out = []
    for i, k in enumerate(toks):
        if k == "|" and out and out[-1].endswith("~"): continue
        out.append(k)
    return tr.play(" ".join(out))
Track.p = play

s = Song(tempo=88, banks=["0C", "0E", "0F", "14", "10", "0B"], beats=4, volume=75, mute="pause", variation=["bass", "cel", "orb", "pizz", "bell", "tri", "tick", "tock"])   # SEQ_LEVEL_SLO | SEQ_VARIATION: clockwork only, no voices or strings
GUITAR, STR, CHO, BOX, BEL, SNO = range(6)
RING = [(1, 32700), (60, 26500), (240, 17500), (480, 7000), (240, 0), (-1, 0)]          # long bell-like decay for the looped vibraphone sample
SOFT = [(1, 32700), (90, 19000), (240, 7000), (200, 0), (-1, 0)]                         # shorter, for accompaniment
V = lambda ext, delay=5, rate=46: (rate, ext, delay)                                     # extent 4 = about +-14 cents, delay unit = 1/15 s
s.instrument("bass",  6, bank=GUITAR, vol=90, pan=64, reverb=12, prio=9)
s.instrument("vib",  15, bank=GUITAR, vol=90, pan=56, reverb=38, prio=11, env=RING, release=28)
s.instrument("cel",   0, bank=BOX,    vol=127, pan=74, reverb=45, prio=10)
s.instrument("glint", 5, bank=STR,    vol=124, pan=104, reverb=55, prio=4, release=28)
s.instrument("str",   0, bank=STR,    vol=60, pan=44, reverb=42, prio=5, release=32, vib=V(3))
s.instrument("cello", 1, bank=STR,    vol=66, pan=86, reverb=40, prio=6, release=22, vib=V(3))
s.instrument("choir", 1, bank=CHO,    vol=60, pan=64, reverb=50, prio=7, release=40, vib=V(2, 7, 42))
s.instrument("horn",  6, bank=SNO,    vol=62, pan=84, reverb=40, prio=8, vib=V(3, 6))
s.instrument("flute", 7, bank=GUITAR, vol=88, pan=70, reverb=40, prio=10, vib=V(5, 5, 48))
s.instrument("pizz",  3, bank=STR,    vol=112, pan=34, reverb=28, prio=5)
s.instrument("bell",  4, bank=BEL,    vol=92, pan=64, reverb=60, prio=6)
s.instrument("tri",  13, bank=GUITAR, vol=84, pan=98, reverb=40, prio=3)
s.instrument("tick", bank=GUITAR, vol=122, pan=26, reverb=20, prio=4, drums={"hi": 61, "rim": 16, "clave": 63}, panmix=127)
s.instrument("tock", bank=GUITAR, vol=116, pan=102, reverb=20, prio=4, drums={"lo": 54, "low": 51, "tom": 41}, panmix=127)
s.instrument("cym",  11, bank=GUITAR, vol=70, pan=80, reverb=40, prio=3)
s.instrument("orb",  15, bank=GUITAR, vol=84, pan=36, reverb=42, prio=6, env=SOFT, release=24)

I = s.section("intro", 4); A = s.section("A", 8); A2 = s.section("A2", 8); B = s.section("B", 8); C = s.section("C", 8); Z = s.section("A3", 10)

# ---------------------------------------------------------------------------------------------- melody
# a sentence: motif, motif a step higher, then shorter breaths, and a cadence that turns up instead of closing
m12 = "v100 E5/4. v86 D5/8 v94 G4/2 | r/8 v80 A4 v86 B4 v94 E5 v98 C5/4. v80 B4/8 | "
A_ = m12 + "v102 E5/4. v88 D5/8 v96 A4/2 | r/8 v82 B4 v88 C5 v96 E5 v100 D5/4. v82 C5/8 | v108 G5/4. v94 F5/8 v98 C5/4 r/8 v84 A4/8 | v104 F5/4. v90 E5/8 v94 A4/4 r/8 v80 B4/8 | v98 C5/4. v84 A4/8 v94 D5/2 | r/1 |"
A2_ = m12 + "v104 E5/4 v84 F5/16 v88 E5 v90 D5/8 v98 A4/2 | r/8 v84 B4 v92 C5 v100 E5 v108 G5/4. v92 E5/8 | v112 A5/4. v98 G5/8 v98 C5/4 r/8 v86 C5/8 | v106 G5/4. v94 F5/8 v96 C5/4 r/8 v88 E5/8 | v98 D5/4. v86 C5/8 v94 Ab4/2 | v90 G4/2. r/4 |"
# the third time it climbs once more and closes with the motif itself, twice as slow: E5 - D5 | G4
A3_ = m12 + "v106 E5/4 v86 F5/16 v90 E5 v92 D5/8 v100 A4/2 | r/8 v86 B4 v94 C5 v102 E5 v110 G5/4. v94 E5/8 | v114 A5/4. v100 G5/8 v100 C5/4 r/8 v88 C5/8 | v108 F5/4. v94 E5/8 v98 A4/4 r/8 v84 B4/8 | r/8 v90 C5/8 v96 D5 v104 F5 v112 A5/4. v94 G5/8 | v102 E5/2. v88 D5/4 | v92 G4/1 | r/1 |"
for t in ("vib", "cel"): A[t].p(A_); A2[t].p(A2_); Z[t].p(A3_)

# ---------------------------------------------------------------------------------------------- intro
I["vib"].p("v74 E5/4. v60 D5/8 v68 G4/2 | r/1 | v76 E5/4. v62 D5/8 v70 A4/2 | r/1 |")
I["cel"].p("v100 E6/4. v78 D6/8 v84 G5/2 | r/1 | v100 E6/4. v84 D6/8 v92 A5/2 | r/2 v66 G5/8 v72 A5 v78 C6 v84 D6 |")
I["bell"].p("v84 G5/1 | r/1 | v80 A5/1 | r/1 |")
I["choir"].p("v72 E4/1 | v78 D4/1 | v80 E4/1 | v82 D4/1 |").voice(1).p("v66 C4/1~ | C4/1 | v72 C4/1~ | C4/1 |").ramp("vol", 0, 8, 38, 62)
I["bass"].p("v90 F2/1 | r/2 v78 F2/8 r/8 v84 C3/4 | v88 F2/2. v76 C3/8 E3/8 | v88 G2/2 v76 D3/4 v80 G2/4 |")
I["str"].voice(0).p("r/1 | r/1 | v74 A3/1 | v78 A3/1 |").ramp("vol", 8, 15, 28, 60)

# ---------------------------------------------------------------------------------------------- bass
A["bass"].p("v98 F2/2. v80 C3/8 v84 E3/8 | v96 F2/2 r/8 v78 F2/8 v84 G2 v88 D3 | v98 E2/2. v80 B2/8 v84 D3 | v96 A2/2 r/8 v78 A2/8 v86 E3/4 |"
               "v98 D3/2. v82 A2/8 v82 F2 | v98 G2/2 r/8 v78 G2/8 v84 D3 v88 F3 | v96 Bb2/2. v82 F3/8 v84 D3 | v94 G2/2 r/4 v82 D3/8 v84 G2 |")
A2["bass"].p("g90 v100 F2/4. v84 C3/8 r/8 v82 C3/8 v90 A3/4 | v98 F2/4. v84 D3/8 r/8 v80 D3/8 v88 G3/4 | v100 E2/4. v84 B2/8 r/8 v82 B2/8 v90 D3/4 | v98 A2/4. v84 E3/8 r/8 v82 E3/8 v88 G3/4 |"
                "v102 F2/4. v84 C3/8 r/8 v84 C3/8 v92 E3/4 | v100 D3/4. v84 A2/8 r/8 v82 A2/8 v88 C3/4 | v98 Bb2/4. v84 F3/8 r/8 v80 F3/8 v86 D3/4 | v96 G2/2. v84 G2/4 |")
B["bass"].p("v98 Ab2/1 | v92 Ab2/2. v82 Eb3/4 | v96 G2/1 | v94 C3/2. v82 G2/4 | v98 F2/2. v84 C3/4 | v98 Bb2/2 v90 F2/2 | v102 Db3/2. v86 Ab2/4 | v100 C#3/2 v92 B2/2 |")
C["bass"].set(0, "vol", 80).p("g60 v100 A2/4 r/4 v90 E3/4 r/4 | v98 A2/4 r/4 v88 C#3/4 r/4 | v100 G#2/4 r/4 v90 D#3/4 r/4 | v98 G#2/4 r/4 v88 B2/4 r/4 |"
               "v102 F#2/4 r/4 v92 C#3/4 r/4 | v100 F#2/4 r/4 v92 A2/4 r/4 | g85 v104 B2/4 r/4 v98 F#2/4 v100 B2/4 | v106 G2/4 r/4 v104 G2/4 v98 D3/8 v100 F3/8 |")
Z["bass"].p("g95 v106 F2/4. v88 C3/8 v96 A3/4 v86 G3/8 v84 C3 | v104 F2/4. v88 D3/8 v96 G3/4 v86 F3/8 v84 D3 | v106 E2/4. v88 B2/8 v96 G3/4 v86 D3/8 v84 B2 | v104 A2/4. v88 E3/8 v94 G3/4 v84 E3/8 v86 A2 |"
               "v106 D3/4. v88 A2/8 v94 F3/4 v84 C3/8 v84 D3 | v104 G2/4. v88 D3/8 v94 F3/4 v84 D3/8 v84 A2 | v102 Bb2/4. v86 F3/8 v90 D3/4 v82 C3/8 v80 Bb2 | v98 A2/4. v82 E3/8 v88 C3/4 v82 A2/4 |"
               "v92 G2/1 | v84 G2/2. r/4 |")

# ---------------------------------------------------------------------------------------------- pads: three independent lines, common tones tied
def lines(tr, *v):
    for k, x in enumerate(v): tr.voice(k).p(x)
    return tr
lines(A["str"], "v76 E4/1~ | E4/2 v80 D4/2~ | D4/1 | v80 E4/1 | v84 F4/1~ | F4/1 | v84 D4/1 | v80 F4/2 v74 D4/2 |",
                "v72 C4/1 | v72 B3/2 v74 C4/2 | v70 B3/1 | v76 C4/1~ | C4/2~ C4/1~ | C4/2 | v78 A3/1 | v76 C4/1 |".replace("C4/2~ C4/1~ | C4/2", "C4/1~ | C4/1"),
                "v72 A3/1 | v72 G3/1~ | G3/1~ | G3/1 | v78 A3/1~ | A3/1 | v76 F3/1 | v74 G3/1 |").ramp("vol", 0, 6, 46, 58).ramp("vol", 16, 22, 58, 70).ramp("vol", 28, 32, 70, 50)
lines(A["choir"], "r/1 | r/1 | r/1 | r/1 | r/1 | v66 C5/2 v70 A4/2 | v72 F4/1 | v68 G4/1 |").ramp("vol", 20, 26, 26, 50).ramp("vol", 28, 32, 50, 30)
lines(A2["choir"], "v78 E4/1~ | E4/2 v80 D4/2~ | D4/1 | v80 C4/2 v82 E4/2 | v84 E4/1 | v84 F4/1~ | F4/1~ | F4/1 |",
                   "v72 A3/1 | v72 G3/1~ | G3/1~ | G3/1 | v80 A3/1~ | A3/1 | v78 Ab3/1 | v76 Bb3/1 |").ramp("vol", 0, 8, 44, 58).ramp("vol", 16, 20, 58, 68).ramp("vol", 27, 32, 68, 54)
A2["horn"].p("r/2 v78 C4/4 v84 D4 | v88 G4/4. v78 E4/8 v82 D4/2 | r/2 v78 G3/4 v82 B3 | v86 C4/2. r/4 | r/2 v82 C4/4 v88 E4 | v92 A4/4. v84 G4/8 v86 D4/2 | r/2 v78 F4/4 v80 D4 | v80 Bb3/2. r/4 |")
lines(B["str"], "v80 Eb4/1 | v82 D4/1~ | D4/1 | v82 Eb4/1~ | Eb4/1 | v86 F4/1 | v88 Eb4/1~ | D#4/1 |",
                "v76 C4/1 | v76 Bb3/1~ | Bb3/1~ | Bb3/1 | v80 C4/1~ | C4/1 | v84 Ab3/1~ | Ab3/1 |",
                "v76 G3/1 | v76 F3/1~ | F3/1 | v78 G3/1 | v80 Ab3/1~ | Ab3/1 | v84 F3/1 | v82 E3/1 |").ramp("vol", 0, 8, 46, 58).ramp("vol", 16, 26, 58, 74).ramp("vol", 28, 32, 74, 50)
lines(C["choir"], "r/1 | r/1 | r/1 | r/1 | v70 E4/1~ | E4/1 | v80 E4/1 | v88 D4/1 |", "r/1 | r/1 | r/1 | r/1 | v66 C#4/1~ | C#4/1 | v78 C#4/1 | v86 C4/1 |",
                  "r/1 | r/1 | r/1 | r/1 | v66 A3/1~ | A3/1~ | A3/1~ | A3/1 |").ramp("vol", 16, 24, 24, 48).ramp("vol", 24, 32, 48, 78)
lines(C["str"], "r/1 | r/1 | v64 B4/1~ | B4/1 | r/1 | r/1 | v76 F#4/1 | v84 F4/1 |").ramp("vol", 8, 12, 24, 42).ramp("vol", 24, 32, 44, 74)
lines(Z["choir"], "v96 E4/1~ | E4/2 v88 D4/2~ | D4/1 | v88 E4/1 | v92 F4/1~ | F4/2 v88 E4/2 | v86 D4/1 | v82 E4/1 | v80 D4/1~ | D4/1 |",
                  "v82 C4/1 | v80 B3/2 v82 C4/2 | v80 B3/1 | v84 C4/1~ | C4/1~ | C4/1 | v82 A3/1 | v80 C4/1~ | C4/1~ | C4/1 |",
                  "v82 A3/1 | v80 G3/1~ | G3/1~ | G3/1 | v86 A3/1~ | A3/1 | v80 F3/1 | v78 G3/1~ | G3/1~ | G3/1 |").set(0, "vol", 68).ramp("vol", 28, 38, 68, 32)
# strings sing the theme with the celesta when it comes back
Z["str"].p(re.sub(r"v(\d+)", lambda m: f"v{int(m[1]) - 12}", A3_)).set(0, "vol", 108).ramp("vol", 27, 34, 108, 50)
Z["horn"].p("r/2 v84 C4/4 v90 D4 | v94 G4/4. v84 E4/8 v88 D4/2 | r/2 v84 G3/4 v88 B3 | v92 C4/2. r/4 | r/2 v90 F4/4 v94 G4 | v96 A4/4. v88 G4/8 v90 D4/2 | r/2 v82 F4/4 v84 D4 | v82 C4/2. r/4 | r/1 | r/1 |").set(0, "vol", 68)

# ---------------------------------------------------------------------------------------------- B: the slow tune
b = "v84 Eb4/2. v80 F4/4 | v90 Bb4/2. r/4 | v86 F4/2. v82 G4/4 | v92 C5/2 v88 D5/4 r/4 | v90 Ab4/2. v88 Bb4/4 | v98 Eb5/2. v90 D5/4 | v96 C5/2. v98 Eb5/4 | v90 B4/2. r/4 |"
B["choir"].p(b).set(0, "vol", 116)
B["horn"].p(b).set(0, "vol", 66)
B["cello"].p("r/1 | r/1 | r/1 | r/1 | v84 Ab4/2. v80 Bb4/4 | v92 Eb5/2. v84 D5/4 | v90 C5/2. v92 Eb5/4 | v84 B4/2. r/4 |").set(0, "vol", 70)
B["cel"].p("r/1 | r/2 v80 G5/8. v68 F5/16 v78 Bb4/4 | r/1 | r/2 r/8 v80 D6/16 v70 C6 v78 F5/4 | r/1 | r/2 v84 F6/8. v72 Eb6/16 v80 Ab5/4 | r/1 | r/2 v84 E6/8. v72 D#6/16 v80 G#5/4 |")

# ---------------------------------------------------------------------------------------------- C: planets and flute
C["flute"].p("r/4 v88 G#5/4. v78 F#5/8 v84 B4/4~ | B4/2 r/2 | r/4 v88 F#5/4. v78 E5/8 v84 C#5/4~ | C#5/4 r/4 v74 B4/8 v80 D#5 v88 F#5/4 |"
                "r/4 v92 E5/4. v80 D#5/8 v86 G#4/4~ | G#4/4 r/4 v78 A4/8 v82 B4 v88 C#5/4 | v90 E5/4 v94 F#5 v98 G#5 v102 A5 | v106 A5/2 v100 G5/2 |")
def planet(tr, period, first, notes, dur8, v0, v1):
    """one note every `period` eighths, starting at eighth `first`, louder towards the conjunction on the next downbeat"""
    t = first; k = 0
    while t < 64:
        bar = t // 8; pool = notes[bar]; p = pool[k % len(pool)]
        tr.rewind(t / 2).note(p, dur8 / 2, int(v0 + (v1 - v0) * t / 64)); t += period; k += 1
planet(C["cel"], 3, 1, [["E6", "B5", "C#6"]] * 2 + [["D#6", "B5", "F#6"]] * 2 + [["C#6", "E6", "B5"]] * 2 + [["B5", "F#6", "C#6"], ["D6", "G6", "C6"]], 2, 66, 104)
planet(C["orb"], 5, 14, [["E4", "B4"]] * 2 + [["F#4", "B4"]] * 2 + [["E4", "C#5"]] * 2 + [["B4", "F#4"], ["A4", "D5"]], 3, 78, 104)
C["pizz"].p("g70 v88 A3/4 r/4 v78 E4/4 r/4 | v86 A3/4 r/4 v78 C#4/4 r/4 | v88 G#3/4 r/4 v78 D#4/4 r/4 | v86 G#3/4 r/4 v78 B3/4 r/4 | v90 F#3/4 r/4 v80 C#4/4 r/4 | v88 F#3/4 r/4 v82 A3/4 r/4 | v94 B3/4 r/4 v88 F#3/4 v90 B3 | v98 G3/4 r/4 v96 G3/4 v92 D4/8 v96 F4 |")

# ---------------------------------------------------------------------------------------------- accompaniment
A["orb"].p("r/2 r/8 v70 C5/8 v64 A4 v60 E4 | v74 D4/4 r/2. | r/2 r/8 v70 B4/8 v64 G4 v60 D4 | v74 C4/4 r/2. | r/2 r/4 v72 F4/4 | r/2 r/4 v70 D4/8 v66 C4 | r/2 r/8 v72 A4/8 v66 F4 v62 D4 | v70 C4/8 v66 F4 v70 G4 v76 C5 v72 D5/4 r/4 |")
A["glint"].p("r/1 | r/1 | r/2 r/8 v66 B5/16 v72 D6 v68 G6/4 | r/1 | r/1 | r/1 | r/1 | r/2 r/8 v64 D6/16 v70 C6 v66 G6/4 |")
A2["pizz"].p("g80 v86 A3/8 r/4 v80 C4/8 r/4 v84 E4/4 | v84 G3/8 r/4 v78 D4/8 r/4 v82 G4/4 | v86 G3/8 r/4 v80 B3/8 r/4 v84 D4/4 | v84 G3/8 r/4 v80 C4/8 r/8 v76 E4 v80 G4 v84 A4 | v90 A3/8 r/4 v84 C4/8 r/4 v88 E4/4 | v86 A3/8 r/4 v82 D4/8 r/4 v84 F4/4 | v84 Ab3/8 r/4 v80 D4/8 r/4 v82 F4/4 | v80 Bb3/8 r/4 v74 D4/8 r/2 |")
A2["glint"].p("r/1 | r/2. r/8 v70 G6/8 | r/1 | r/1 | r/2 r/8 v74 E6/16 v78 G6 v72 C6/4 | r/1 | r/2 r/8 v72 C6/8 v68 D6 v64 F6 | r/8 v72 D6/8 v66 Bb5 v62 F5 r/2 |")
B["orb"].p("v84 C4/8 v78 Eb4 v82 Bb4 v88 C5 v80 G5/2 | r/1 | v84 G3/8 v78 D4 v82 F4 v88 Bb4 v80 D5/2 | r/1 | v86 F3/8 v80 C4 v84 Eb4 v88 Ab4 v84 C5 v78 G5/4. | r/1 | v88 F3/8 v82 C4 v86 Ab4 v90 C5 v88 F5 v80 C5/4. | v84 E3/8 v78 B3 v82 G#4 v86 D#5/8 r/2 |")
Z["orb"].p("r/2 r/8 v80 C5/8 v74 A4 v70 E4 | v82 D4/4 r/2. | r/2 r/8 v80 B4/8 v74 G4 v70 D4 | v82 C4/4 r/2. | r/2 r/4 v80 F4/4 | r/2 r/4 v78 E4/8 v72 D4 | v84 F4/4 r/2. | v78 C4/4 r/8 v72 G4 v76 A4 v70 E4 r/4 | v76 F4/8 v70 A4 v74 C5 v78 D5 r/2 | r/1 |")
Z["glint"].p("r/2. v80 C6/16 v84 E6 v88 G6 v80 B6 | r/1 | r/2. v80 B5/16 v84 D6 v88 G6 v78 A6 | r/1 | r/2. v84 C6/16 v88 E6 v92 F6 v82 A6 | r/1 | r/2. v78 D6/16 v82 F6 v84 A6 r/16 | r/1 | r/1 | r/1 |")
Z["cel"].voice(1).p("v74 E6/4. v62 D6/8 v68 G5/2 | r/1 | v76 E6/4. v64 D6/8 v70 A5/2 | r/1 | v80 A6/4. v68 G6/8 v72 C6/4 r/4 | v76 F6/4. v64 E6/8 v68 A5/4 r/4 | r/1 | r/1 | v76 E6/4. v62 D6/8 v68 G5/2 | r/2. v56 B4/8 v66 D5 |")

# ---------------------------------------------------------------------------------------------- the clock
TICK = "x...o...x...o..."
def clock(sec, tick, tock, v):
    sec["tick"].grid("hi", tick, vel=v); sec["tock"].grid("lo", tock, vel=v)
clock(I, "x....... x....... x....... x.....o." + "x....... x....... x....... x...o.o.", ("....x... ....x... " * 4)[:0] + "....x.......x..." * 3 + "....x.......x.o.", 92)
clock(A, ("x.......x......." + "x.......x.....o.") * 4, ("....x.......x..." + "....x.o.....x...") * 4, 94)
clock(A2, ("x...o...x...o..." + "x...o...x...o.o.") * 4, ("....x..o....x..." + "....x..o....x.o.") * 4, 94)
clock(B, "x..............." * 8, "........x......." * 7 + "........x.......", 84)
clock(C, ("x..ox...x..ox.o." + "x..ox...x.o.x...") * 4, ("..x...x...x...x." + "..x...x.o.x...x.") * 4, 88)
clock(Z, ("x...o...x...o..." + "x...o...x...o.o.") * 4 + "x.......x......." + "x.......x.......", ("....x..o....x..." + "....x..o....x.o.") * 4 + "....x.......x..." + "....x...........", 90)
A["tri"].p("r/1 | r/1 | r/1 | r/1 | v80 A5/1 | r/1 | r/1 | r/1 |"); A2["tri"].p("v84 A5/4 " + "r/8 v70 G5/8 " * 1 + "r/2 | " + "r/4. v70 G5/8 r/4. v64 G5/8 | " * 7)
Z["tri"].p("v96 A5/4 r/8 v76 G5/8 r/4. v70 G5/8 | " + "r/4. v76 G5/8 r/4. v70 G5/8 | " * 3 + "v90 A5/4 r/8 v76 G5/8 r/4. v70 G5/8 | " + "r/4. v74 G5/8 r/4. v66 G5/8 | " * 3 + "r/1 | r/1 |")
B["bell"].p("v88 Eb5/1 | r/1 | r/1 | r/1 | v84 C5/1 | r/1 | r/1 | r/1 |"); Z["pizz"].p("g60 v104 A3/4 r/2. | r/1 | v98 G3/4 r/2. | r/1 | v104 A3/4 r/2. | r/1 | v96 F3/4 r/2. | r/1 | r/1 | r/1 |"); Z["bell"].p("v100 G5/1 | r/1 | r/1 | r/1 | v92 A5/1 | r/1 | r/1 | r/1 | v80 G5/1 | r/1 |"); A2["bell"].p("v84 E5/1 | r/1 | r/1 | r/1 | r/1 | r/1 | r/1 | r/1 |")
Z["cym"].p("v84 C#3/1 | r/1 | r/1 | r/1 | v70 C#3/1 | r/1 | r/1 | r/1 | r/1 | r/1 |")
# winding the spring: a ratchet before C and, after the clock has nearly run down, before the tune starts again
B["tick"].voice(1).rewind(28 + 2).grid("rim", "o.o.o.o.xxxx xxxx".replace(" ", "")[:16], step="32", vel=72)
Z["tick"].voice(1).rewind(36 + 2).grid("rim", "o.o.o.o.xxxxxxxx", step="32", vel=64)
Z.set_tempo(36, 84).set_tempo(38, 80); A.set_tempo(0, 88)

# ---------------------------------------------------------------------------------------------- small irregularities of a human hand
def humanize():
    for sec in s.sec.values():
        for tr in sec.tr.values():
            for k, v in enumerate(tr.v):
                for e in v.ev:
                    h = (e[0] * 7 + tr.inst.ch * 31 + k * 13 + (e[2] or 0) * 5) * 2654435761 % 4294967296 / 4294967296
                    e[3] = max(1, min(127, int(round(e[3] + (h - .5) * 7))))
humanize()

s.play("intro", "A", "A2", "B", "C", "A3", loop="A")

if __name__ == "__main__":
    export(s, "slo")          # writes src/audio/custom/slo.inc.c; `check.py slo` measures it
