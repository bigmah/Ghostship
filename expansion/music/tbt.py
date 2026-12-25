"""Toybox Tumble: a toy-soldier march for music box, glockenspiel and toy drums. Our own composition.

  python3 expansion/music/tbt.py      writes src/audio/custom/tbt.inc.c

Someone winds the toys up (ratchet, drums), they march (D major), the tin general passes by (B minor), they march again with everybody
joining in. Then it is bedtime: the march tune, half as fast, in B flat as a lullaby. The spring runs down one note before the end, on A.
The key turns three times, and that A becomes the dominant of D: off they go again.

  intro 4 | A 8  A2 8  B 8  A3 8 | C 8  C2 8 | wind 2 | back to A          (bars of 4/4, march 116, lullaby 100 -> 58)
"""
from m64lib import *

MARCH, LULLABY = 116, 100
s = Song(tempo=MARCH, banks=["14", "10", "0D", "1A", "0E", "0C"], volume=80, mute="pause",
         variation=["box", "comb", "glock", "whis", "horn", "str", "flute", "tri"])     # SEQ_LEVEL_TBT | SEQ_VARIATION: without drums and basses, for quiet rooms
BOX, BELL, WHISTLE, BRASS, PIZZ, FLUTE = range(6)           # indices of the banks above
s.instrument("box",   0, bank=BOX,     vol=127, pan=58, reverb=22, prio=9, release=24)                       # the tune
s.instrument("comb",  1, bank=BOX,     vol=88,  pan=74, reverb=26, prio=5, release=24)                       # the music box's low teeth
s.instrument("glock", 4, bank=BELL,    vol=115, pan=88, reverb=34, prio=6, release=30)
s.instrument("whis",  4, bank=WHISTLE, vol=86,  pan=48, reverb=28, prio=9)                                    # the sample brings its own vibrato
s.instrument("trum",  0, bank=BRASS,   vol=122, pan=86, reverb=26, prio=7, vib=(48, 8, 20))
s.instrument("horn",  2, bank=BRASS,   vol=84,  pan=36, reverb=26, prio=6, vib=(40, 6, 30), release=60)
s.instrument("trom",  1, bank=BRASS,   vol=124, pan=44, reverb=14, prio=7)
s.instrument("str",   3, bank=BRASS,   vol=50,  pan=70, reverb=38, prio=4)
s.instrument("pizz",  3, bank=PIZZ,    vol=120, pan=34, reverb=18, prio=4)
s.instrument("bass",  6, bank=WHISTLE, vol=104, pan=64, reverb=8,  prio=8)
s.instrument("flute", 7, bank=FLUTE,   vol=66,  pan=54, reverb=34, prio=9, vib=(46, 9, 34))
s.instrument("snare", 12, bank=WHISTLE, vol=127, pan=76, reverb=10, prio=5, release=60)
s.instrument("tri",   13, bank=FLUTE,  vol=80,  pan=96, reverb=30, prio=3)
s.instrument("drums", bank=WHISTLE, vol=122, reverb=12, prio=6, drums={"kick": 12, "kick2": 15, "rim": 16, "tamb": 33, "tom1": 28, "tom2": 26, "tom3": 24, "tin": 50, "clave": 63,
                                                                      **{f"r{k}": 51 + k for k in range(12)}})
FINE = {"whis": 3, "str": 1, "pizz": 2, "glock": 1, "bass": -2}   # pitch bend in steps of 9 cents: these samples are 10-37 cents off [measured]
SN = "G2"                                                   # a small, bright snare drum

def bars(n, *lines): assert len(lines) == n, (len(lines), n); return " | ".join(lines) + " | "

def shape(tr, first=5, third=2, off=-5, seed=3):
    """Accent the beats a little and let nothing sound typed in: the drum major leans on one, the off-beats are lighter."""
    for v in tr.v:
        for k, e in enumerate(v.ev):
            q = e[0] % (4 * TPB); d = first if q == 0 else third if q == 2 * TPB else 0 if q % TPB == 0 else off
            rise = max(-4, min(4, (e[2] - 75) // 3)) if tr.inst.name in ("box", "whis", "flute") else 0      # the tune leans into its high notes
            e[3] = max(1, min(127, e[3] + d + rise + (k * seed * 7 + e[2] * 5) % 5 - 2))

# ------------------------------------------------------------------------------------------------ the tune

TUNE_1 = bars(4, "D5/4 F#5 r/8 B5 A5 F#5", "G5/8 E5 C#5/4 A4 r", "E5/4 G5 r/8 B5 A5 G5", "F#5/8 A5 D5/4 r/2")
TUNE_2 = bars(4, "r/8 D6 C#6 A5 r/8 B5 A5 F#5", "G5/4 r/8 E5 G#5/4 r/8 B5", "A5/8 E5 C#6/4 r/8 B5 A5 G#5", "A5/4 E5 A5 r")
TUNE_3 = bars(4, "D5/4 F#5 r/8 B5 A5 F#5", "G5/8 E5 C#5/4 A4 r", "E5/4 G5 r/8 B5 A5 G5", "F#5/8 A5 D6/4 r/2")
TUNE_4 = bars(4, "r/8 D6 C6 A5 r/8 B5 A5 G5", "r/8 Bb5 A5 G5 F#5/4 D5", "B4/8 C#5 D5 E5 G5/4 C#5", "D5/4 A4 D5 r")

def ratchet(tr, beat, first, n, vel=98):
    """one turn of the key: the clicks rise as the spring gets tighter"""
    tr.voice(1).rewind(beat)
    for k in range(n): tr.note(f"r{first + k}", "16", vel + 3 * k)
    return tr

def winding(sec):
    d = sec["drums"]
    ratchet(d, 0, 0, 5); ratchet(d, 2, 3, 5); ratchet(d, 4, 5, 7, 102)
    d.voice(0).rewind(6).note("kick", "4", 90).note("kick", "4", 104)
    sec["comb"].play("v96 g98 r/4 A4 r C#5 r/4 r/8. E5/16 E5/2")
    sn = sec["snare"].rewind(6)
    for k in range(16): sn.note(SN, "32", 34 + 4 * k)       # the roll that calls them to attention

# ------------------------------------------------------------------------------------------------ intro
i = s.section("intro", 4)
winding(i)
i["trum"].rewind(8).play("v96 g70 A4/8. A4/16 D5/4 F#5/4 r/4 | E5/8. E5/16 C#5/4 A4/4 r/4 |")
i["bass"].rewind(8).play("v100 g55 D3/4 A2 D2 r | A2/4 E2 A2 A2/8 C#3 |")
i["pizz"].rewind(8).play("v92 g50 r/4 [F#3 A3 D4] r [F#3 A3 D4] | r/4 [G3 C#4 E4] r [G3 C#4 E4]/8 [G3 C#4 E4] |")
i["glock"].rewind(8).play("v92 r/2. F#6/8 D6 | r/2. A5/8 A5 |")
i["snare"].rewind(8).grid(SN, "X..ox.o.x..ox.o. x..ox.o.xoxoxxxx", vel=88)
i["drums"].voice(0).rewind(8).grid("kick", "x...x...x....... x...x...x...x...", vel=104)

# ------------------------------------------------------------------------------------------------ A: the soldiers, by themselves
a = s.section("A", 8); a.set_tempo(0, MARCH)
a["box"].play("v103 g88 " + TUNE_1 + TUNE_2)
a["glock"].play("v96 " + bars(8, "r/1", "r/2. E6/8 E6", "r/1", "r/2 r/8 B6 A6 F#6", "r/1", "r/1", "r/1", "r/2. A6/8 G6"))
a["bass"].play("v98 g55 " + bars(8, "D2/4 r A2 r/8 A2", "C#3/4 r A2 r/8 A2", "E2/4 r B2 r/8 G2", "F#2/4 r/8 F#2 D3/4 r/8 D3",
                                 "D3/4 r/8 D3 B2/4 r/8 B2", "G2/4 r/8 G2 G#2/4 r/8 G#2", "A2/4 r B2 E2", "A2/4 E2 A2/8 B2 C#3 A2"))
a["pizz"].play("v90 g50 " + bars(8, "r/4 [F#3 A3 D4] r [F#3 A3 D4]", "r/4 [G3 C#4 E4] r [G3 C#4 E4]/8 [G3 C#4 E4]", "r/4 [G3 B3 E4] r [G3 B3 E4]", "r/4 [A3 D4 F#4]/8 [A3 D4 F#4] r/4 [A3 D4 F#4]",
                                 "[A3 D4 F#4]/4 r [B3 D4 F#4] r", "r/4 [B3 E4 G4] r [B3 D4 E4]", "r/4 [A3 C#4 E4] r [G#3 D4 E4]", "[A3 C#4 E4]/4 [A3 C#4 E4] [A3 C#4 E4] [G3 C#4 E4]"))
a["snare"].grid(SN, "X..ox.o.x..ox.o. X..ox.o.x...x.x. X..ox.o.x..ox.oo X..ox...x.o.x.o."
                    "..x.x.o...x.x.o. X..ox.o.x..ox.o. X..ox.o.x..ox.oo x...x...x.oxoxxx", vel=94)
a["drums"].grid("kick", ("x.......x......." * 3 + "x.......x...x...") + "x.......x......." * 3 + "x...x...x.......", vel=100)
a["drums"].voice(1).rewind(7).note("clave", "8", 88).note("clave", "8", 96)

# ------------------------------------------------------------------------------------------------ A2: answer, and home
b = s.section("A2", 8)
b["box"].play("v104 g88 " + TUNE_3 + TUNE_4)
b["box"].voice(1).play("v84 g88 " + bars(8, "A4/4 D5 r/2", "C#5/8 C#5 A4/4 E4 r", "B4/4 E5 r/2", "D5/8 F#5 F#5/4 r/2", "r/1", "r/1", "r/1", "v70 F#4/4 C#4 F#4 r"))
b["glock"].play("v94 " + bars(8, "F#6/4 r/2.", "r/2. E6/8 E6", "r/1", "r/2 r/8 A5 D6 F#6", "r/8 D7 C7 A6 r/2", "r/8 Bb6 A6 G6 F#6/4 r", "r/1", "D6/4 A5 D6 r"))
b["bass"].play("v100 g55 " + bars(8, "D3/4 r A2 r/8 F#2", "E2/4 r A2 A2/8 C#3", "E3/4 r B2 r/8 G2", "F#2/4 D2 D3/8 C#3 B2 A2",
                                  "C3/4 r/8 C3 B2/4 r/8 B2", "Bb2/4 r/8 Bb2 A2/4 r/8 A2", "G2/4 E2 A2 r/8 A2", "D3/4 A2 D2 r"))
b["pizz"].play("v90 g50 " + bars(8, "r/4 [F#3 A3 D4]/8 [F#3 A3 D4] r/4 [F#3 A3 D4]", "r/4 [G3 C#4 E4] r [G3 C#4 E4]/8 [G3 C#4 E4]", "r/4 [G3 B3 E4]/8 [G3 B3 E4] r/4 [G3 B3 E4]", "r/4 [A3 D4 F#4] r/2",
                                 "[F#3 A3 D4]/4 r [G3 B3 D4] r", "[G3 Bb3 D4]/4 r [F#3 A3 D4] [F#3 A3 D4]", "r/4 [G3 B3 E4] r [G3 C#4 E4]", "[F#3 A3 D4]/4 [E3 A3 C#4] [F#3 A3 D4] r"))
b["snare"].grid(SN, "x..ox.o.x..ox.o. X..ox.o.x...x.x. X..ox.o.x..ox.oo X..ox...xooxoxoo"
                    "..x.x.o...x.x.o. ..x.x.o.X..ox.o. X..ox.o.x..ox.oo x...x...x...oxxx", vel=98)
b["drums"].grid("kick", "x.......x......." * 4 + "x.......x......." * 3 + "x...x...x.......", vel=104)
b["drums"].voice(1).rewind(7).note("clave", "8", 88).note("clave", "8", 96)
b["tri"].rewind(0).note("A5", "4", 80).rewind(16).note("A5", "4", 74)

# ------------------------------------------------------------------------------------------------ B: the tin general passes, whistling
p = s.section("B", 8)
p["whis"].play("v96 g94 " + bars(8, "F#5/4. G5/8 F#5/4 B4", "G5/4. A5/8 G5/4 E5", "A5/4. G5/8 F#5 E5 D5 C#5", "D5/2 r/2",
                                 "B5/4. A5/8 G5/4 D5", "G5/4. F#5/8 E5/4 B4", "D5/8 E5 G#5 B5 D6/4 B5", "C#6/4 A5 r/2"))
p["box"].play("v96 g88 " + bars(8, "r/1", "r/2. B5/8 E6", "r/1", "r/4 r/8 A5 D6 C#6 B5 A5", "r/1", "r/2. G5/8 B5", "r/1", "r/1"))
p["trum"].play("v92 g62 " + bars(8, "r/1", "r/1", "r/1", "r/2 A4/8t A4 A4 D5/4", "r/1", "r/1", "r/1", "r/4 r/8 A4/16 A4 C#5/4 E5"))
p["trom"].play("v96 g68 " + bars(8, "B2/4 F#2 B2 r/8 D3", "E3/4 B2 E3 r/8 B2", "A2/4 E2 C#3 r/8 A2", "D3/4 A2 D2 r",
                                 "G2/4 D3 G2 r/8 F#2", "E2/4 B2 E2 r/8 F#2", "G#2/4 B2 E3 E2", "A2/4 E2 A2/8 B2 C#3 A2"))
p["bass"].play("v92 g45 " + bars(8, "B2/4 r B2 r", "E3/4 r E3 r", "A2/4 r C#3 r", "D3/4 r D2 r", "G2/4 r G2 r", "E2/4 r E2 r", "G#2/4 r E3 r", "A2/4 r A2/8 r C#3 r"))
OFF = lambda c, c2=None: f"r/8 {c}/8 r/8 {c}/8 r/8 {c2 or c}/8 r/8 {c2 or c}/8"
PAIR = lambda c: f"r/8 {c}/8 {c}/8 r/8 r/8 {c}/8 {c}/8 r/8"
p["pizz"].play("v84 g50 " + bars(8, OFF("[F#3 B3 D4]"), OFF("[G3 B3 E4]"), OFF("[G3 C#4 E4]"), "r/8 [F#3 A3 D4]/8 r/8 [F#3 A3 D4]/8 r/2",
                                 PAIR("[G3 B3 D4]"), PAIR("[G3 B3 E4]"), PAIR("[G#3 B3 D4]"), "r/8 [A3 C#4 E4]/8 r/8 [A3 C#4 E4]/8 r/4 [G3 C#4 E4]/4"))
p["str"].rewind(16).play("v80 g98 " + bars(4, "[B3 D4 G4]/1", "[B3 E4 G4]/1", "[B3 D4 G#4]/1", "[C#4 E4 A4]/2 [C#4 E4 G4]/2")).ramp("vol", 16, 30, 24, 62)
p["snare"].grid(SN, "X.xxX.x.X.xxX.x. X.xxX.x.X.xxX.x. X.xxX.x.X.xxX.x. X...X...X.......""X.xxX.x.X.xxX.x. X.xxX.x.X.xxX.xx X.xxX.x.X.xxX.xx X...x.oox.ooxxxx", vel=88)
p["drums"].grid("kick", "x...x...x...x..." * 3 + "x...x...x......." + "x...x...x...x..." * 3 + "x...x...x...x...", vel=98)
p["drums"].voice(1).rewind(29).note("tom1", "8", 90).note("tom1", "8", 96).note("tom2", "8", 100).note("tom3", "8", 108)
p["tri"].note("A5", "4", 80).rewind(16).note("A5", "4", 80)

# ------------------------------------------------------------------------------------------------ A3: everybody
c = s.section("A3", 8)
c["box"].play("v104 g88 " + TUNE_3.replace("C#5/4 A4 r", "C#5/4 A4 C#5/8 D5") + TUNE_4)
c["box"].voice(1).play("v84 g88 " + bars(8, "A4/4 D5 r/2", "C#5/8 C#5 A4/4 E4 r", "B4/4 E5 r/2", "D5/8 F#5 F#5/4 r/2", "r/8 F#5 F#5 F#5 r/8 G5 F#5 D5", "r/8 G5 F#5 D5 D5/4 A4", "G4/8 A4 B4 C#5 E5/4 G4", "v70 F#4/4 C#4 F#4 r"))
c["glock"].play("v90 o+12 " + TUNE_3.replace("C#5/4 A4 r", "C#5/4 A4 C#5/8 D5").replace("D6/4 r/2", "D6/4 v98 D6/16 B5 A5 F#5 D5 B4 A4 F#4 v90") + TUNE_4.replace("D5/4 A4 D5 r", "D5/4 A4 D5 D5"))
c["horn"].play("v88 g96 " + bars(8, "A4/2 F#4/4 D4", "E4/2. G4/8 A4", "B4/2 G4/4 E4", "A4/4. G4/8 F#4/4 E4", "F#4/2 G4", "G4/2 F#4", "G4/4. F#4/8 E4/2", "F#4/2 D4"))
c["bass"].play("v102 g55 " + bars(8, "D3/4 r A2 r/8 F#2", "E2/4 r A2 A2/8 C#3", "E3/4 r B2 r/8 G2", "F#2/4 D2 D3/8 C#3 B2 A2",
                                  "C3/4 r/8 C3 B2/4 r/8 B2", "Bb2/4 r/8 Bb2 A2/4 r/8 A2", "G2/4 E2 A2 r/8 A2", "D3/4 A2 D2 r"))
c["trom"].play("v90 g62 " + bars(8, "D3/4 r A2 r", "A2/4 r A2 r", "E3/4 r B2 r", "D3/4 r r/2", "C3/2 B2", "Bb2/2 A2", "G2/4 E2 A2 r", "D3/4 A2 D2 r"))
c["pizz"].play("v92 g50 " + bars(8, "r/4 [F#3 A3 D4] r [F#3 A3 D4]", "r/4 [G3 C#4 E4] r [G3 C#4 E4]/8 [G3 C#4 E4]", "r/4 [G3 B3 E4] r [G3 B3 E4]", "r/4 [A3 D4 F#4] r/2",
                                 "[F#3 A3 D4]/4 r [G3 B3 D4] r", "[G3 Bb3 D4]/4 r [F#3 A3 D4] [F#3 A3 D4]", "r/4 [G3 B3] r [G3 C#4]", "[F#3 A3]/4 [E3 A3] [F#3 A3] r"))
c["snare"].grid(SN, "x..ox.o.x..ox.o. X..ox.o.x...x.x. X..ox.o.x..ox.oo X..ox...XoxoXoxx"
                    "..x.x.o...x.x.o. ..x.x.o.X..ox.o. X..ox.o.x..ox.oo x...x...x.......", vel=102)
c["drums"].grid("kick", "x...x...x...x..." * 4 + "x.......x......." * 2 + "x...x...x...x..." + "x...x...x.......", vel=98)
c["drums"].voice(1).grid("tamb", "....x.......x..." * 7 + "x...x...x.......", vel=88)
c.set_tempo(30, 111).set_tempo(31, 105)
c["tri"].note("A5", "4", 84).rewind(16).note("A5", "4", 80).rewind(30).note("A5", "4", 80)

# ------------------------------------------------------------------------------------------------ C: bedtime. The march, half as fast, as a lullaby
def clock(sec, n):
    for _ in range(n): sec["drums"].note("r11", "2", 66).note("r7", "2", 56)

l = s.section("C", 8); l.set_tempo(0, LULLABY)
l["box"].play("v104 g96 " + bars(8, "Bb4/2 D5", "G5/4. F5/8 D5/2", "Eb5/4. D5/8 C5/4 G4", "Bb4/4 A4/8 Bb4 C5/4 r", "D5/2 F5", "Bb5/4. G5/8 Gb5/2", "F5/4. D5/8 Eb5/4 C5", "Bb4/2. r/4"))
l["comb"].play("v80 g96 " + bars(8, "Bb3/4 [D4 F4] F3 [D4 F4]", "G3/4 [Bb3 Eb4] Bb3/8 Eb4 G4/4", "C4/4 [Eb4 G4] Bb3 [Eb4 G4]", "F3/4 [C4 Eb4] A3/8 C4 Eb4/4",
                                 "D4/4 [F4 Bb4] Bb3 [D4 F4]", "G3/4 [Bb3 Eb4] Gb3 [Bb3 Eb4]", "F3/4 [Bb3 D4] F3 [A3 Eb4]", "Bb3/4 D4/8 F4 Bb4/4 r"))
l["bass"].rewind(16).play("v78 g90 " + bars(4, "D3/2. r/4", "Eb3/2 Eb3", "F2/2 F2", "Bb2/2. r/4"))
l["str"].rewind(16).play("v78 g99 " + bars(4, "[F3 Bb3]/1", "[G3 Bb3]/2 [Gb3 Bb3]", "[F3 Bb3]/2 [F3 A3]", "[F3 Bb3]/1")).ramp("vol", 16, 28, 14, 46)
l["str"].voice(2).rewind(16).play(bars(4, "D4/1", "Eb4/1", "D4/2 Eb4", "D4/2 F4/4 Eb4"))
clock(l, 8)      # the nursery clock
l["box"].set(0, "reverb", 40)
l["tri"].note("A5", "2", 50)
l["glock"].play("v70 D6/2")

m = s.section("C2", 8); m.set_tempo(0, LULLABY)
m["flute"].play("v92 g96 " + bars(8, "Bb4/4. C5/8 D5/2", "G5/4. F5/8 D5/4. D5/8", "Eb5/4. D5/8 C5/4 G5", "F5/4. Eb5/8 C5/2", "D5/2 F5", "Bb5/4. G5/8 Gb5/2", "r/1", "r/1"))
m["box"].play("v90 g96 " + bars(8, "r/2 r/8 F5 D6/4", "r/2 r/8 Bb5 G5/4", "r/1", "r/2 A5/8 C6 Eb6/4", "r/2 r/8 D6 Bb5/4", "r/1", "v100 F5/4. D5/8 Eb5/4 C5", "C5/4 r A4/2"))
m["comb"].play("v78 g96 " + bars(8, "Bb3/8 F4 D4/4 r/2", "Eb3/8 Bb3 G4/4 r/2", "C4/8 G4 Eb4/4 Bb3/8 D4 G4/4", "F3/8 C4 A4/4 r/2", "D4/8 F4 Bb4/4 r/2", "Eb4/8 Bb4 G4/4 Gb3 [Bb3 Eb4]", "F3/4 [Bb3 D4] F3 [A3 Eb4]", "[F3 A3 Eb4]/2 r"))
m["bass"].play("v80 g90 " + bars(8, "Bb2/2 F2", "Eb2/2 Bb2", "C3/2 Bb2", "A2/2 F2", "Bb2/2 D3", "Eb3/2 Eb3", "F2/2 F2", "r/1"))
m["str"].play("v80 g99 " + bars(8, "[F3 Bb3]/1", "[G3 Bb3]/1", "[G3 Bb3]/1", "[F3 A3]/1", "[F3 Bb3]/1", "[G3 Bb3]/2 [Gb3 Bb3]", "[F3 Bb3]/2 [F3 A3]", "r/1")).ramp("vol", 0, 20, 44, 58).ramp("vol", 22, 28, 58, 22)
m["str"].voice(2).play(bars(8, "D4/2. F4/4", "D4/1", "Eb4/2 D4/4 C4", "Eb4/2. C4/4", "F4/2 D4", "Eb4/1", "D4/2 Eb4", "r/1"))
clock(m, 6); m["box"].set(0, "reverb", 40)
for beat, bpm in ((22, 97), (24, 92), (25, 87), (26, 81), (27, 74), (28, 66), (29, 60), (30, 58)): m.set_tempo(beat, bpm)

# ------------------------------------------------------------------------------------------------ the key turns, and off they go
w = s.section("wind", 2); w.set_tempo(0, MARCH)
winding(w)
w["trum"].rewind(6).play("v90 g60 A4/8t A4 A4 A4/4")
w["bass"].rewind(6).play("v98 g55 A2/8 B2 C#3 A2")

for sec in s.sec.values():
    for nm, tr in sec.tr.items():
        if nm in FINE: tr.set(0, "bend", FINE[nm])
        if not tr.inst.drums and nm not in ("snare", "tri"): shape(tr, *((3, 1, -3) if sec in (l, m) else ()))
s.play("intro", "A", "A2", "B", "A3", "C", "C2", "wind", loop="A")

if __name__ == "__main__":
    export(s, "tbt")          # writes src/audio/custom/tbt.inc.c; `check.py tbt` measures it
