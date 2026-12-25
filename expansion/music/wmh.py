#!/usr/bin/env python3
"""Windmill Hollow (gSeqWmh): a warm folk waltz, G major, 3/4, 136 BPM. Original composition; the instruments are the game's banks.

Form (84 bars, loops from A):
  intro 4   the mill starts to turn: wooden ticks and guitar
  A    16   ocarina sings the tune over guitar and bass
  A2   16   accordion takes it, ocarina answers, strings join, both end it in thirds and sixths
  B    16   E minor: harmonica and ocarina in canon over plucked strings, then everything fills up like a balloon
  C    24   lift-off in B flat: the bass climbs step by step under the strings (8), they glide in sixths with the flute above (8), it floats (8)
  D     8   landing: falling calls handed from instrument to instrument, back to the turning mill
The motif is "reach": long, short, then a leap that gets wider each time (D, E, G ... A), answered by a short-long fall.
"""
from m64lib import *

s = Song(tempo=136, banks=["0C", "0B", "25", "0E", "0D", "21"], beats=3, volume=71, variation=["oca", "gtr", "bass", "pizz", "vla", "mill"])
FL, GT, HM, ST, BS, AC = range(6)                       # bank indices
s.instrument("oca",  6, bank=HM, vol=127, pan=74, reverb=26, prio=10, vib=(42, 7, 6))      # pan flute: the ocarina of the piece
s.instrument("gtr",  0, bank=GT, vol=127, pan=38, reverb=14, prio=4, release=44)
s.instrument("bass", 6, bank=BS, vol=127, pan=62, reverb=6,  prio=8)
s.instrument("acc",  0, bank=AC, vol=100, pan=50, reverb=18, prio=7)
s.instrument("harm", 0, bank=HM, vol=127, pan=52, reverb=26, prio=9, vib=(40, 7, 8))
s.instrument("str",  0, bank=ST, vol=90,  pan=84, reverb=34, prio=9)
s.instrument("vla",  7, bank=HM, vol=80,  pan=44, reverb=34, prio=3)
s.instrument("flute", 7, bank=FL, vol=80, pan=80, reverb=34, prio=9, vib=(44, 6, 7))
s.instrument("horn", 6, bank=GT, vol=80,  pan=30, reverb=30, prio=4)
s.instrument("pizz", 3, bank=ST, vol=127, pan=92, reverb=24, prio=5)
s.instrument("mill", bank=FL, vol=127, prio=4, reverb=12, drums={"lo": 52, "mid": 56, "hi": 60, "rim": 16})
s.instrument("perc", bank=FL, vol=104, prio=6, reverb=8, drums={"bod": 44, "bodhi": 48, "tamb": 34})
s.instrument("tri",  13, bank=FL, vol=70, pan=96, reverb=24, prio=3)
s.instrument("cym",  11, bank=FL, vol=80, pan=88, reverb=20, prio=3)
s.instrument("vib",  15, bank=FL, vol=72, pan=104, reverb=40, prio=3)

# ------------------------------------------------------------------------------------------------ helpers

BAR = 3 * TPB
_seed = [7]
def rnd(n):
    """small repeatable 'hand' noise, 0..n"""
    _seed[0] = (_seed[0] * 1103515245 + 12345) & 0x7FFFFFFF
    return (_seed[0] >> 12) % (n + 1)

def put(sec, inst, tick, ticks, p, vel, gate=.96, slide=None):
    """one note at an absolute tick of the section, on the first free layer; rings on until the section ends at most"""
    tr = sec[inst]; ticks = min(ticks, sec.len - tick); p = tr.key(p)
    for v in tr.v:
        if all(e[0] + e[1] <= tick or e[0] >= tick + ticks for e in v.ev):
            v.ev.append([tick, ticks, p, max(1, min(127, vel)), gate, slide]); return
    raise ValueError(f"{sec.name}/{inst}: no free layer at beat {tick / TPB}")

def ev_at(tr, bar, beat, voice=0):
    t = int(round(((bar - 1) * 3 + beat - 1) * TPB))
    for e in tr.v[voice].ev:
        if e[0] == t: return e
    raise ValueError(f"{tr.inst.name}/{tr.sec.name}: no note at bar {bar} beat {beat}")

def grace(tr, bar, beat, p, ticks=4, voice=0):
    """folk 'cut': a very short upper note that steals its time from the note it decorates"""
    e = ev_at(tr, bar, beat, voice); tr.v[voice].ev.append([e[0], ticks, tr.key(p), max(1, e[3] - 14), .9, None]); e[0] += ticks; e[1] -= ticks

def scoop(tr, bar, beat, frm, part=60, voice=0):
    """slide into the note from `frm` during the first part/256 of it"""
    ev_at(tr, bar, beat, voice)[5] = (0x81, frm, part)

def shape(tr, bars=4, rise=.5, tail=8, voice=0):
    """phrase dynamics: higher notes a little louder, the end of each phrase softer, downbeats leaned on"""
    ev = tr.v[voice].ev
    if not ev: return
    mean = sum(e[2] for e in ev) / len(ev)
    for e in ev:
        x = (e[0] % (bars * BAR)) / (bars * BAR); v = e[3] + (e[2] - mean) * rise
        if x > .7: v -= tail * (x - .7) / .3
        if e[0] % BAR == 0: v += 3
        e[3] = int(max(1, min(127, v)))

VOICING = {   # guitar, low to high
    "G": "G3 B3 D4", "G9": "G3 A3 D4", "Em7": "G3 B3 E4", "C": "G3 C4 E4", "CM7": "G3 B3 E4", "G/B": "G3 D4 G4", "Am7": "A3 C4 E4", "Bm7": "A3 D4 F#4",
    "D7": "F#3 A3 C4", "D7s": "G3 A3 D4", "Cm6": "G3 C4 Eb4", "F9": "A3 C4 Eb4", "D/F#": "A3 D4 F#4", "Em": "G3 B3 E4", "Bm/D": "F#3 B3 D4", "Am": "A3 C4 E4",
    "Em/G": "G3 B3 E4", "F": "A3 C4 F4", "D": "F#3 A3 D4", "Cm7": "G3 Bb3 Eb4", "F7": "A3 C4 Eb4",
    "Bb": "F3 Bb3 D4", "Bb/D": "F3 Bb3 F4", "Eb": "G3 Bb3 Eb4", "C7/E": "G3 Bb3 C4", "F/": "A3 C4 F4", "D7/F#": "A3 C4 D4", "Gm": "Bb3 D4 G4", "Gm/F": "Bb3 D4 G4",
    "EbM7": "G3 Bb3 D4", "Dm7": "A3 C4 F4", "Cm": "G3 C4 Eb4", "F/Eb": "A3 C4 F4", "Bb7/Ab": "F3 Bb3 D4", "Gm/D": "Bb3 D4 G4",
}
def guitar(sec, bar, chord, pat, vel=78):
    """hand patterns, one bar each; chords are rolled by the thumb and ring on"""
    x, y, z = VOICING[chord].split(); T0 = (bar - 1) * BAR; E = TPB // 2
    def n(e8, p, ln, dv=0, late=0): put(sec, "gtr", T0 + int(e8 * E) + late, int(ln * E) - late, p, vel + dv - rnd(6), .98)
    def roll(e8, ps, ln, dv=0):
        for k, p in enumerate(ps): n(e8, p, ln, dv - 3 * (len(ps) - 1 - k), 3 * k)
    if   pat == "w": roll(2, (x, y, z), 2, 0); roll(4, (y, z), 2, -12)              # waltz: two soft strums, the second lighter
    elif pat == "s": roll(2, (x, y, z), 3, 2); n(5, y, 1, -14)                      # strum and an after-beat
    elif pat == "p": n(1, x, 3, -10); n(2, y, 3, -4); n(3, z, 3, 0); n(4, y, 2, -10)  # picked up and back
    elif pat == "q": n(2, z, 4, 2); n(3, y, 3, -8); n(4, x, 2, -8)                  # picked down
    elif pat == "h": n(0, x, 4, -6); n(1, y, 3, -8); n(2, z, 4, 0)                  # held
    elif pat == "2": roll(2, (y, z), 4, 0)                                          # one light strum, rest
    elif pat == "r": n(0, x, 2, -4); n(1, y, 2, -6); n(2, z, 3, 0); n(4, y, 1, -6)    # rolling, for the lift-off
    elif pat == ".": pass
    else: raise ValueError(pat)

def drums(sec, inst, name_, bars, pat, vel=80):
    """six eighths per bar, repeated or listed; X x o ."""
    pat = pat.replace(" ", "").replace("|", ""); n = bars * 6
    for i in range(n):
        c = pat[i % len(pat)]
        if c != ".": put(sec, inst, i * TPB // 2, TPB // 2, name_, {"X": int(vel * 1.18), "x": vel, "o": int(vel * .66)}[c] - rnd(5), .9)

# ------------------------------------------------------------------------------------------------ intro: the mill starts to turn

i = s.section("intro", 4)
for b, (c, p) in enumerate(zip(("G9", "CM7", "G9", "D7s"), "pwp2"), 1): guitar(i, b, c, p, 90)
i["bass"].play("v92 g90 G2/2 D3/4 | C3/2 G2/4 | G2/2 D3/4 | D3/2 A2/4 |")
i["acc"].play("v76 g99 [G3 D4]/2. | [G3 E4]/2. | [G3 D4]/2. | [A3 D4]/4. r/8 r/4 |").ramp("vol", 0, 5, 30, 72).ramp("vol", 6, 11, 72, 44)
drums(i, "mill", "lo", 4, "x..... x..... x..... x.....", 104); drums(i, "mill", "hi", 4, "..x.o. ....o. ..x.o. ..x...", 88)
i["oca"].play("v90 g95 r/2. | r/2. | r/2. | r/4. D4/8 E4/8 G4/8 |")

# ------------------------------------------------------------------------------------------------ A: the tune

CA = "G9 Em7 CM7 G/B Am7 Bm7 C D7s G9 Em7 CM7 G/B C Cm6 D7 G".split()
a = s.section("A", 16)
a["oca"].play("""v98 g96 A4/4. B4/8 D5/4 | B4/4 G4/4. r/8 | A4/4. B4/8 E5/4 | D5/2 r/4 |
 G5/4. F#5/8 E5/4 | F#5/4 D5/4 B4/4 | C5/2 B4/8 G4/8 | A4/4. r/8 E4/8 G4/8 |
 A4/4. B4/8 D5/4 | B4/4 G4/4. r/8 | A4/4. B4/8 E5/4 | D5/4 G5/2 |
 A5/4. G5/8 E5/4 | Eb5/4. D5/8 C5/4 | B4/4 C5/8 B4/8 A4/4 | G4/2 r/4 |""")
a["bass"].play("""v92 g88 G2/2 D3/4 | E2/2 B2/4 | C3/2 G2/4 | B2/2 r/4 | A2/2 E3/4 | B2/2 F#3/4 | C3/4. B2/8 C3/4 | D3/4 C3/4 A2/4 |
 G2/2 B2/4 | E3/2 D3/4 | C3/2 G2/4 | B2/2 G2/4 | C3/2 E3/4 | C3/4 Eb3/2 | D3/2 F#2/4 | G2/4 B2/4 D3/4 |""")
for b, (c, p) in enumerate(zip(CA, "ps w2 pw s2 ps wq ps q.".replace(" ", "")), 1): guitar(a, b, c, p, 88)
a["acc"].play("v72 g99" + " r/2. |" * 12 + " [E4 G4]/2. | [Eb4 G4]/2. | [C4 F#4]/2. | [B3 D4]/2 r/4 |").set(0, "vol", 40).ramp("vol", 36, 41, 40, 78).ramp("vol", 42, 47, 74, 40)
drums(a, "mill", "lo", 16, "x..... x..... x..... x.....", 98); drums(a, "mill", "hi", 16, "..x.o. ....o. ..x.o. ...oo.", 82)
shape(a["oca"], 4)
grace(a["oca"], 5, 1, "A5"); grace(a["oca"], 10, 1, "C5"); scoop(a["oca"], 13, 1, "G5", 50)

# ------------------------------------------------------------------------------------------------ A2: accordion, answers, strings

CA2 = "G9 Em7 C G/B Am7 Bm7 C D7s G9 Em7 C G/B C Cm6 F9 G".split()
a2 = s.section("A2", 16)
a2["acc"].play("""v94 g94 A4/4. B4/8 D5/4 | B4/8 C5 B4 A4 G4/4 | A4/4. B4/8 E5/4 | D5/2 r/4 |
 G5/8 A5 G5 F#5 E5/4 | F#5/4 D5/4 B4/4 | C5/8 D5 C5 B4 G4/4 | A4/2 r/4 |
 v82 D4/4. G4/8 B4/4 | G4/4 E4/2 | E4/4. G4/8 C5/4 | B4/4 D5/2 | C5/4. C5/8 C5/4 | C5/4. Bb4/8 A4/4 | F4/4 A4/4 F4/4 | G4/2. |""")
a2["oca"].play("""v90 g95 r/2. | r/2. | r/2. | r/4. G5/8 B5/4 | r/2. | r/2. | r/2. | r/4. D4/8 E4/8 G4/8 |
 v100 A4/4. B4/8 D5/4 | B4/4 G4/2 | A4/4. B4/8 E5/4 | D5/4 G5/2 | A5/4. G5/8 E5/4 | Eb5/4. D5/8 C5/4 | A4/4 C5/4 A4/4 | B4/2 r/4 |""")
a2["str"].play("""v80 g99 r/4 D4/2 | E4/2 D4/4 | C4/2. | D4/2. | E4/2. | D4/2 F#4/4 | E4/2. | C4/4. r/8 r/4 |
 D4/2. | G4/2 E4/4 | E4/2 C4/4 | D4/2. | G4/2 E4/4 | Eb4/2. | Eb4/2. | D4/2. |""")
a2["vla"].play("r/2. | r/2. | r/2. | r/2. | r/2. | r/2. | r/2. | r/2. | v74 g99 B3/2. | B3/2. | G3/2. | B3/2. | C4/2. | C4/2. | A3/2. | G3/2. |")
a2["bass"].play("""v96 g88 G2/4. D3/8 G3/4 | E3/2 B2/4 | C3/4. G2/8 C3/4 | B2/2 G2/4 | A2/4. E3/8 C3/4 | B2/2 F#3/4 | C3/2 E3/4 | D3/2 A2/4 |
 G2/2 D3/4 | E2/2 G2/4 | C3/2 C3/4 | B2/2 D3/4 | C3/2 G2/4 | C3/4 Eb3/2 | F2/2 C3/4 | G2/2. |""")
for b, (c, p) in enumerate(zip(CA2, "sw ps ws ph 2p 2p 2q 2h".replace(" ", "")), 1): guitar(a2, b, c, p, 82)
drums(a2, "mill", "lo", 16, "x..... x..... x..... x.....", 88); drums(a2, "mill", "hi", 16, "..x.o. ....o. ..x.o. ...oo.", 72)
drums(a2, "perc", "bod", 16, "X..... X...x. X..... X..xx.", 78); drums(a2, "perc", "tamb", 16, "..o.o. ..o.o. ..o.o. ..o.x.", 62)
a2["str"].ramp("vol", 0, 12, 60, 86).ramp("vol", 24, 33, 86, 104).ramp("vol", 42, 48, 98, 72)
a2["vla"].ramp("vol", 24, 33, 66, 90).ramp("vol", 42, 48, 86, 60)
shape(a2["acc"], 4); shape(a2["oca"], 4)
grace(a2["acc"], 4, 1, "E5"); grace(a2["acc"], 6, 1, "G5"); grace(a2["oca"], 9, 1, "B4"); grace(a2["oca"], 12, 2, "A5"); scoop(a2["oca"], 13, 1, "G5", 50); grace(a2["oca"], 14, 1, "F5")

# ------------------------------------------------------------------------------------------------ B: canon in E minor, then the balloon fills

CB = "Em Bm/D C G/B Am Em/G F D Em Bm/D C G/B Am7 Bm7 Cm7 F7".split()
b_ = s.section("B", 16)
b_["harm"].play("""v96 g97 r/4 B4/4 E5/4 | F#5/2. | r/4 G4/4 C5/4 | D5/2. | r/4 A4/4 E5/4 | D5/2. | r/4 C5/4 F5/4 | E5/2 F#5/4 |
 v102 G5/2 F#5/8 E5/8 | F#5/2 D5/4 | E5/4. G5/8 E5/4 | D5/4 B4/2 | A4/4 C5/2 | B4/4 D5/2 | C5/4 Eb5/2 | F5/2. |""")
b_["oca"].play("""v84 g97 r/2. | r/4 B4/4 D5/4 | E5/2. | r/4 G4/4 B4/4 | C5/2. | r/4 B4/4 G4/4 | A4/2. | r/2. |
 r/2. | r/2. | r/2. | r/2. | r/2. | r/2. | r/2. | r/2. |""")
b_["flute"].play("v84 g99" + " r/2. |" * 15 + " r/4 A4/8 C5/8 Eb5/8 A5/8 |")
b_["bass"].play("""v84 g94 E2/2. | D3/2. | C3/2. | B2/2. | A2/2. | G2/2. | F2/2 C3/4 | D3/2 F#2/4 |
 E2/2 B2/4 | D3/2 B2/4 | C3/2 G2/4 | B2/2 G2/4 | A2/4 E3/2 | B2/4 F#3/2 | C3/4 G3/2 | F2/4 C3/4 F3/4 |""")
PZ = {"Em": "G4 B4 E4", "Bm/D": "F#4 B4 D4", "C": "G4 C5 E4", "G/B": "G4 B4 D4", "Am": "A4 C5 E4", "Em/G": "G4 B4 E4", "F": "A4 C5 F4", "D": "A4 D4 F#4", "Am7": "A4 C5 G4", "Bm7": "A4 D5 F#4", "Cm7": "Bb4 Eb5 G4", "F7": "A4 Eb5 F4"}
for b, c in enumerate(CB, 1):
    x, y, z = PZ[c].split(); T0 = (b - 1) * BAR; H = TPB // 2; v = 100 + (b > 8) * 6
    if b % 2: put(b_, "pizz", T0 + 2 * H, H, x, v); put(b_, "pizz", T0 + 2 * H, H, z, v - 12); put(b_, "pizz", T0 + 4 * H, H, y, v - 10)
    else: put(b_, "pizz", T0 + 1 * H, H, z, v - 14); put(b_, "pizz", T0 + 2 * H, H, x, v - 6); put(b_, "pizz", T0 + 3 * H, H, y, v)
for b, c in enumerate(CB, 1):
    if b > 8: guitar(b_, b, c, "2h2h2.2."[b - 9], 74 + (b - 9))
b_["acc"].play("v70 g99 [E3 B3]/2. | [B3 D4] | [G3 E4] | [G3 D4] | [A3 E4] | [G3 E4] | [C4 F4] | [A3 F#4] | r | r | r | r | [A3 E4] | [B3 F#4] | [C4 G4] | [A3 C4] |")
b_["vla"].play("v78 g99" + " r/2. |" * 8 + " [G3 B3]/2. | [F#3 B3] | [G3 C4] | [G3 B3] | E4 | F#4 | G4 | A4 |")
for k in range(4): b_["acc"].ramp("vol", k * 6, k * 6 + 3, 52, 76, 5).ramp("vol", k * 6 + 3, k * 6 + 5.5, 76, 52, 5)
b_["acc"].ramp("vol", 36, 48, 54, 100)
b_["vla"].set(0, "vol", 58).ramp("vol", 24, 36, 56, 72).ramp("vol", 36, 48, 72, 116)
drums(b_, "mill", "lo", 16, "x..... ......", 80)
for b in (1, 5, 9, 11, 13, 14, 15): put(b_, "tri", (b - 1) * BAR, TPB * 2, "A5", 74)
for b, v in ((13, 64), (14, 72), (15, 80), (16, 88)):
    put(b_, "perc", (b - 1) * BAR, TPB, "bod", v); put(b_, "perc", (b - 1) * BAR + 2 * TPB, TPB // 2, "bod", v - 14); put(b_, "perc", b * BAR - TPB // 2, TPB // 2, "bodhi", v - 10)
shape(b_["harm"], 4); shape(b_["oca"], 4)
scoop(b_["harm"], 2, 1, "E5", 50); scoop(b_["harm"], 9, 1, "F#5", 50); grace(b_["harm"], 12, 1, "E5"); scoop(b_["harm"], 16, 1, "Eb5", 70)

# ------------------------------------------------------------------------------------------------ C: lift-off, then floating

CC = "Bb Bb/D Eb C7/E F/ D7/F# Gm Gm/F Eb F/Eb Dm7 Gm Cm7 F7 Bb Bb7/Ab EbM7 Bb/D Cm7 Dm7 EbM7 Cm6 Gm/D D7".split()
c_ = s.section("C", 24); R = " r/2. |"
c_["str"].play("""v102 g99 Bb4/2 C5/4 | F5/2. | Bb4/2 C5/4 | G5/2. | C5/4 F5/4 A5/4 | A5/4. Bb5/8 C6/4 | Bb5/2. | A5/4 G5/2 |
 G5/2 Bb5/4 | A5/4. G5/8 F5/4 | F5/2 A5/4 | G5/4. F5/8 D5/4 | Eb5/2 G5/4 | F5/4. Eb5/8 C5/4 | D5/4 F5/4 Bb5/4 | Ab5/2. |""")
c_["str"].voice(1).play("""v88 g99 Bb3/2 C4/4 | F4/2. | Bb3/2 C4/4 | G4/2. | C4/4 F4/4 A4/4 | A4/4. Bb4/8 C5/4 | Bb4/2. | A4/4 G4/2 |
 Eb5/2 G5/4 | C5/4. Bb4/8 A4/4 | D5/2 F5/4 | Bb4/2 G4/4 | C5/2 Eb5/4 | A4/4. G4/8 Eb4/4 | Bb4/4 D5/4 F5/4 | D5/2. |""")
c_["str"].voice(2).rewind(48).play("v66 g99 [Bb3 G4]/2. | [D4 F4] | [Eb4 G4] | [F4 A4] | [Bb3 G4] | [Eb4 G4] | [D4 G4] | [D4 F#4] |")
c_["flute"].play("""v90 g98 Bb5/2 r/4 | r/4 D5/4 F5/4 | r/2. | r/4 E5/4 G5/4 | r/4 A5/4 C6/4 | D6/2 r/4 | D6/4. Eb6/8 F6/4 | C6/4 Bb5/2 |
 v86 r/8 Bb5 C6 D6 Eb6/4 | C6/2. | r/8 A5 Bb5 C6 D6/4 | Bb5/2 r/4 | r/8 G5 A5 Bb5 C6/4 | A5/2 r/4 | r/2. | F6/2. |
 v66 D6/2. | D6/2 Bb5/4 | C6/2. | C6/2 A5/4 |""" + R * 4)
c_["oca"].play("v94 g96" + R * 16 + """ C5/4. D5/8 F5/4 | D5/4 Bb4/4. r/8 | C5/4. D5/8 G5/4 | F5/2 r/4 | Bb5/4. A5/8 G5/4 | G5/4 Eb5/2 | D5/4. C5/8 Bb4/4 | A4/2 r/4 |""")
c_["horn"].play("""v84 g98 F4/2. | D4/2 F4/4 | Eb4/2 G4/4 | Bb4/2. | A4/2. | D4/2 F#4/4 | G4/2. | D4/2. |
 Eb4/2. | F4/2 C4/4 | D4/2. | D4/2. | Eb4/2. | C4/2. | F4/2. | F4/2. |""" + R * 8)
c_["vla"].play("""v78 g99 D4/2 r/4 | Bb3/2. | G3/2. | C4/2. | C4/2. | A3/2. | Bb3/2 D4/4 | Bb3/2. |
 G3/2. | A3/2. | A3/2. | Bb3/2. | G3/2 Bb3/4 | A3/2. | D4/2. | Bb3/2. | r/2. |""" + R * 7)
for b, x, y in ((17, "Bb5", "D6"), (18, "F5", "D6"), (19, "G5", "Eb6"), (20, "A5", "F5"), (21, "D6", "G5"), (22, "Eb6", "C6")):     # sun glints while the balloon floats
    put(c_, "vib", ((b - 1) * 6 + 3) * TPB // 2, TPB, x, 78); put(c_, "vib", ((b - 1) * 6 + 5) * TPB // 2, TPB // 2, y, 66)
c_["bass"].play("""v102 g92 Bb2/2 F2/4 | D3/2 Bb2/4 | Eb3/2 Bb2/4 | E3/2 C3/4 | F3/2 C3/4 | F#3/2 D3/4 | G3/2 D3/4 | F3/2. |
 Eb3/2 Bb2/4 | Eb3/2 F3/4 | D3/2 D3/4 | G2/2 D3/4 | C3/2 Eb3/4 | F3/2 F2/4 | Bb2/2 D3/4 | Ab2/2. |
 v80 Eb3/2. | D3/2. | C3/2. | D3/2. | Eb3/2. | C3/2. | D3/2. | D3/2 A2/4 |""")
for b, (c, p) in enumerate(zip(CC, "r2r2r2r2 h2h2h2r2 h2h2hq2.".replace(" ", "")), 1): guitar(c_, b, c, p, 90 if b < 17 else 78)
drums(c_, "perc", "bod", 16, "X..x.. x...x. X..x.. x...x. X..x.. x...x. X...X. ..X.xx X..x.. x...x. X..x.. x...x. X..x.. x...xx X...X. x.....", 86)
drums(c_, "perc", "tamb", 16, "..x.x. ..x.o. ..x.x. ..x.xo ..x.x. ..x.o. x..x.. x..xo. ..x.x. ..x.o. ..x.x. ..x.xo ..x.x. ..x.xo x..x.. ......", 74)
for b in (17, 19, 21, 23): put(c_, "tri", (b - 1) * BAR, TPB * 2, "A5", 70)
for b, v in ((1, 92), (7, 80), (9, 88)): put(c_, "cym", (b - 1) * BAR, 3 * TPB, "C#3", v)
c_["str"].ramp("vol", 0, 18, 92, 114).ramp("vol", 36, 48, 114, 78).ramp("vol", 48, 71, 70, 48)
c_["vla"].ramp("vol", 0, 18, 84, 100).ramp("vol", 42, 51, 92, 44)
c_["horn"].ramp("vol", 0, 18, 74, 94).ramp("vol", 42, 48, 88, 62)
c_["flute"].ramp("vol", 45, 48, 80, 52)
shape(c_["str"], 8, .3); shape(c_["oca"], 4)
c_.set_tempo(0, 136); c_.set_tempo(66, 130); c_.set_tempo(69, 122)

# ------------------------------------------------------------------------------------------------ D: landing

CD = "G D/F# Em7 C Am7 D7s G9 D7s".split()
d_ = s.section("D", 8); d_.set_tempo(0, 132); d_.set_tempo(6, 136)
d_["flute"].play("v80 g97 D6/4 B5/2 | r/2. | B5/4 G5/2 | r/2. | r/2. | r/2. | r/2. | r/2. |")
d_["oca"].play("v82 g97 r/2. | A5/4 F#5/2 | r/2. | G5/4 E5/2 | r/2. | r/2. | r/2. | v88 r/4. D4/8 E4/8 G4/8 |")
d_["harm"].play("v86 g97 r/2. | r/2. | r/2. | r/2. | E5/4. D5/8 C5/4 | r/2. | r/2. | r/2. |")
d_["acc"].play("v82 g97 r/2. | r/2. | r/2. | r/2. | r/2. | D5/4 A4/2 | r/2. | r/2. |")
d_["bass"].play("v84 g92 G3/2. | F#3/2. | E3/2. | C3/2 E3/4 | A2/2. | D3/2 A2/4 | G2/2 D3/4 | G2/4 D3/2 |")
d_["vla"].play("v70 g99 [B3 D4]/2. | [A3 D4] | [G3 D4] | [G3 E4] | [G3 C4] | [G3 D4] | r | r |").ramp("vol", 0, 15, 50, 40)
for b, (c, p) in enumerate(zip(CD, "h2h2pspq"), 1): guitar(d_, b, c, p, 86)
drums(d_, "mill", "lo", 8, "...... ...... x..... ...... x..... x..... x..... x.....", 98)
drums(d_, "mill", "hi", 8, "...... ...... ...... ...... ....o. ...o.. ..x.o. ..x...", 82)

s.play("intro", "A", "A2", "B", "C", "D", loop="A")
CHORDS = {"intro": "G9 CM7 G9 D7s".split(), "A": CA, "A2": CA2, "B": CB, "C": CC, "D": CD}

if __name__ == "__main__":
    export(s, "wmh")          # writes src/audio/custom/wmh.inc.c; `check.py wmh` measures it
