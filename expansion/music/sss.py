"""Sweet, Sweet Summit (course 18): a cakewalk for a mountain that is a cake.

F major, 110 bpm, lightly swung sixteenths; the summit trio is in B flat, as in the old cakewalks and marches.
  intro 4 | A 8 | A2 8 | B 8 (D minor, tiptoe) | climb 8 | summit 16 (B flat) | turn 4 | back to A
The tune is one bouncing motif: a line that walks down (A G F E F D) and drops onto a low C between its steps. The trombone
answers with a silly slide, the "climb" lifts the motif a step per bar, and the summit plays it at half speed on horns,
then climbs through G flat and A flat with it, back home to B flat.

Notation: one token per sixteenth. A name starts a note, "-" holds it, "." is silence, "|" separates beats (a bar has 16 tokens).
Suffix ! louder, ? softer; "C4+E4" is a chord; "F#3^D3" slides up from D3, "C3>G2" slides away to G2.
"""
from m64lib import *

SWING = 15          # ticks of the first sixteenth of each pair (12 = straight, 16 = triplets)
STEP = 12
METRE = [7, -5, 1, -3, 3, -5, 1, -3, 5, -5, 1, -3, 3, -5, 1, -2]    # accents by position in the bar

def tick(slot):
    """sixteenth number -> tick, with swing"""
    return slot // 2 * 24 + (SWING if slot % 2 else 0)

def tokens(text, bars):
    t = text.replace("|", " ").split()
    if len(t) != bars * 16: raise ValueError(f"{len(t)} tokens, expected {bars * 16}: {text[:60]}...")
    return t

def line(track, bars, text, vel=90, gate=.92, voice=0, metre=1.0, contour=.5, at=0):
    """Put one melodic line on a track. Louder on strong beats and on high notes, with a little irregularity."""
    tk = tokens(text, bars); ev = []; i = 0
    while i < len(tk):
        if tk[i] == ".": i += 1; continue
        j = i + 1
        while j < len(tk) and tk[j] == "-": j += 1
        ev.append((i, j, tk[i])); i = j
    mean = None
    ps = [midi(re.split(r"[+^>!?]", e[2])[0]) for e in ev]
    mean = sum(ps) / max(1, len(ps))
    for k, ((a, b, s), p) in enumerate(zip(ev, ps)):
        acc = 12 if s.endswith("!") else -16 if s.endswith("?") else 0; s = s.rstrip("!?"); slide = None
        if "^" in s: s, tgt = s.split("^"); slide = (0x81, tgt, 110)
        elif ">" in s: s, tgt = s.split(">"); slide = (0x82, tgt, 255)
        v = vel + acc + METRE[a % 16] * metre + (p - mean) * contour + (a * 7 + k * 5) % 5 - 2
        v = int(max(12, min(127, v)))
        t0, t1 = tick(at * 16 + a), tick(at * 16 + b)
        for n, q in enumerate(s.split("+")):
            vo = track.voice(voice + n); vo.v[voice + n].t = t0
            vo.note(q, f"{t1 - t0}T", v, gate, slide)
    return track

def hits(track, bars, text, key, vel=90, voice=0, at=0):
    """Drum steps: x hit, X accent, o ghost, . rest; spaces and | are ignored."""
    p = re.sub(r"[\s|]", "", text)
    if len(p) != bars * 16: raise ValueError(f"{len(p)} steps, expected {bars * 16}")
    pos = [i for i, c in enumerate(p) if c != "."] + [len(p)]
    for i, j in zip(pos, pos[1:]):
        v = {"x": vel, "X": vel * 1.18, "o": vel * .62}[p[i]] + (i * 11) % 5 - 2
        t0 = tick(at * 16 + i); t1 = tick(at * 16 + min(j, i + 2)); vo = track.voice(voice); vo.v[voice].t = t0
        vo.note(key, f"{t1 - t0}T", int(min(127, v)), 1.0)
    return track

def comp(track, bars, chords, rhythm, vel=80, gate=.5, at=0, metre=1.0):
    """Chords on a rhythm: chords = one entry per half bar ("A3+C4+F4", or . for silence), rhythm = 16 steps per bar as in hits()."""
    ch = chords.split(); p = re.sub(r"[\s|]", "", rhythm)
    if len(ch) != bars * 2 or len(p) != bars * 16: raise ValueError(f"comp: {len(ch)} chords, {len(p)} steps for {bars} bars")
    out = []
    for i, c in enumerate(p):
        h = ch[i // 8]
        out.append("." if c == "." or h == "." else "-" if c == "-" else h + {"x": "", "X": "!", "o": "?"}[c])
    return line(track, bars, " ".join(out), vel, gate, metre=metre, contour=0, at=at)

s = Song(tempo=110, banks=["14", "0C", "0E", "0D", "1A"], beats=4, volume=73, mute="pause",
         variation=["glock", "ring", "pizz", "bass", "bone", "horn", "str", "flute", "ding"])     # SEQ_LEVEL_SSS | SEQ_VARIATION: without drums, trumpet and whistle, for quiet rooms
MB, GTR, STR, SLD, FAN = range(5)
s.instrument("glock",  0, bank=MB,  vol=118, pan=74, reverb=20, prio=9, release=24)          # music box: the body of the glockenspiel
s.instrument("ring",  15, bank=GTR, vol=54,  pan=80, reverb=34, prio=5, release=36)          # vibraphone an octave up: its glassy ring
s.instrument("pizz",   3, bank=STR, vol=127, pan=40, reverb=22, prio=8)
s.instrument("pluck",  3, bank=STR, vol=120, pan=94, reverb=18, prio=4)
s.instrument("bass",   6, bank=SLD, vol=120, pan=62, reverb=6,  prio=8)
s.instrument("bone",   4, bank=STR, vol=127, pan=50, reverb=18, prio=8, vib=(50, 20, 3))
s.instrument("whis",   4, bank=SLD, vol=76,  pan=86, reverb=30, prio=6)
s.instrument("horn",   2, bank=FAN, vol=102, pan=46, reverb=30, prio=9, vib=(45, 4, 6))
s.instrument("trum",   0, bank=FAN, vol=96,  pan=84, reverb=30, prio=7, vib=(48, 4, 5))
s.instrument("drums",     bank=GTR, vol=127, reverb=8, prio=7, drums={"kick": 14, "rim": 16, "clave": 63, "tamb": 34})
s.instrument("hat",   10, bank=SLD, vol=127, pan=88, reverb=6,  prio=3)
s.instrument("ding",  13, bank=GTR, vol=80,  pan=30, reverb=26, prio=4)                      # triangle: G5 closed, A5 open
s.instrument("cym",   11, bank=FAN, vol=92,  pan=70, reverb=20, prio=4)
s.instrument("str",    0, bank=STR, vol=66,  pan=60, reverb=34, prio=4, release=34)
s.instrument("snare", 12, bank=FAN, vol=127, pan=58, reverb=14, prio=6)
s.instrument("flute",  7, bank=GTR, vol=46,  pan=28, reverb=34, prio=6, vib=(46, 4, 5))
WHISTLE_TUNE = 3    # the whistle sample is 30 cents flat; one bend step is 9.4 cents

def up(text, n=12, top=102):
    """the same line, transposed by n semitones (notes that would pass `top` stay where they are)"""
    return re.sub(r"[A-G][#b]?\d", lambda m: name(midi(m[0]) + (n if midi(m[0]) + n <= top else 0)), text)

def answer(sec, bars, text, vel=114):
    """the trombone's silly lines, in octaves"""
    line(sec["bone"], bars, text, vel); line(sec["bone"], bars, up(text), vel - 14, voice=1)

def glock(sec, bars, text, vel=92, ring=.8, at=0, **kw):
    line(sec["glock"], bars, text, vel, at=at, **kw)
    if ring: line(sec["ring"], bars, up(text), int(vel * ring), at=at, **kw)

# ------------------------------------------------------------------------------------------------ the tune

M1 = "A5 . C5 . | . G5 . C5 | F5 . E5 F5 | D5 - - . |"
M3 = "Bb5 . D5 . | . A5 . D5 | G5 . F#5 G5 | E5 - - . |"
M5 = "A5 . C5 . | . G5 . C5 | F5 . G5 A5 | C6 - - . |"
M6 = "D6 - - C6 | - - Bb5 . | Ab5 - - G5 | - - F5 . |"
M7 = "A5 . C5 . | . G5 . C5 | F#5 . E5 F#5 | D5 - - . |"
HALF = "G5 . D5 . | . F5 . D5 | E5 - . . | . . G5? G#5 |"
FULL = "G5 . D5 . | . Bb5 . E5 | F5 . . C5 | F5 . F6! . |"
R = ". . . . | . . . . | . . . . | . . . . |"

ANS1 = ". . A2 . | C3 . . D3 | F3 . F#3^D3 - | - - - . |"        # the trombone's silly answers
ANS2 = ". . G3 . | E3 . . D3 | Db3 . C3^F3 - | - - - . |"
ANS1C = ". . A2 C3 | D3 . F3 D3 | F3 . F#3^A2 - | - - - . |"     # third time: in a hurry, with a bigger slide
ANS2C = ". . G3 E3 | D3 . E3 D3 | Db3 . C3^G3 - | - - - . |"

HARM = "A3+C4+F4 A3+C4+F4  .  .  Bb3+D4+G4 Bb3+C4+E4  .  .  A3+C4+F4 A3+C4+Eb4  Bb3+D4+F4 Bb3+Db4+F4  A3+C4+F4 A3+C4+F#4 "
BASS = """F2 . . F2 | . . C3 . | D3 . . C3 | . . A2 . |   F2 . . . | . . . . | . . . . | . . F#2 . |
          G2 . . G2 | . . D3 . | C3 . . C3 | . . E2 . |   C3 . . . | . . . . | . . . . | . C2 D2 E2 |
          F2 . . F2 | . . C3 . | A2 . . C3 | . . Eb3 . |  Bb2 . . Bb2 | . . F2 . | Db3 . . Db3 | . . Bb2 . |
          C3 . . C3 | . . A2 . | D3 . . D3 | . . F#2 . |"""

def section_intro():
    x = s.section("intro", 4)
    glock(x, 4, "F5 . . C6 | . . A5 . | F6! . . . | . . . . |" + R + R + ". . . . | . . . . | . . E5? F5 | F#5 . G5 G#5 |", 104)
    line(x["pizz"], 4, "F4 . . A4 | . . F4 . | C4 . . . | . . . . |" + R + "C4 . . F4 | . . D4 . | C4 . . . | . . . . | C4 . . F4 | . . G4 . | A4 . . . | . . . . |", 92)
    answer(x, 4, R + ". . C3 . | D3 . . Eb3 | E3 . C3^F3 - | - - - . |" + R + R)
    line(x["bass"], 4, "F2 . . F2 | . . C3 . | F2 . . . | . . . . |" + R + "F2 . . F2 | . . C3 . | D3 . . C3 | . . A2 . | G2 . . G2 | . . D3 . | C3 . . C3 | . C2 D2 E2 |", 98)
    comp(x["pluck"], 4, "A3+C4+F4 A3+C4+F4 . . A3+C4+F4 A3+D4+F4 Bb3+D4+F4 Bb3+C4+E4", "x..x..x.x......." + "." * 16 + "..x...x...x...x." * 2, 78)
    d = x["drums"]
    hits(d, 4, "x..x..x.x......." + "................" + "x.......x......." + "x.......x..x..x.", "kick", 96)
    hits(d, 4, "................" + "x...x...x......." + "....x.......x..." + "....x.......x.x.", "rim", 92, voice=1)
    hits(x["hat"], 4, "." * 32 + "..x...x...x...x." * 2, "F#2", 74)
    hits(x["cym"], 4, "x......." + "." * 56, "C#3", 84)

def section_A(nm, second):
    x = s.section(nm, 8); d = x["drums"]
    glock(x, 8, M1 + R + M3 + R + M5 + M6 + M7 + (FULL if second else HALF), 104)
    answer(x, 8, R + ANS1 + R + ANS2 + R * 4)
    line(x["bass"], 8, BASS + ("G2 . . D3 | . . C3 . | F2 . . C3 | F2 . . . |" if second else "G2 . . G2 | . . B2 . | C3 . . . | . . . . |"), 98)
    comp(x["pluck"], 8, HARM + ("Bb3+D4+F4 A3+C4+F4" if second else "B3+D4+F4 Bb3+C4+E4"),
         ("...x..x....x..x." + "." * 16 + "...x..x....x..x." + "." * 16 + "...x..x....x..x." + "..x..ox...x..ox." + "...x..x..o.x..x." + "..x...x...x.x..." if second else
          "..x...x...x...x." + "." * 16 + "..x...x...x...x." + "." * 16 + "..x...x..x.x..x." + "..x..ox...x..ox." + "..x...x...x...x." + "..x...x...x....."), 80)
    hits(d, 8, "x.....x.x......." + "x..............." + "x.....x.x......." + "x............x.x" + "x.....x.x......." + "x..x..x.x..x..x." + "x.....x.x......." + ("x..x..x.x..xx..." if second else "x..x..x.x......."), "kick", 106)
    hits(d, 8, "....x.......x..o" + "....x.......x..." + "....x.......x..o" + "....x.......x..." + "....x.......x..o" + "....x.......x..o" + "....x.......x..o" + ("....x.....x.x..." if second else "....x...x......."), "rim", 92, voice=1)
    hits(x["hat"], 8, "x.xox.x.x.xox.x." + "..x...x...x...x." + "x.xox.x.x.xox.x." + "..x...x...x...x." + "x.xox.x.x.xox.xo" * 3 + ("x.xox.x.x...x..." if second else "x.xox.x.x......."), "F#2", 84)
    if second:
        line(x["pizz"], 8, ". . . . | . . . . | . . . . | . F4 G4 A4 | C5 . . . | . . . . | . . . . | . . . . |"
             ". . . . | . . . . | . . . . | . G4 A4 Bb4 | C5 . . . | . . . . | . . . . | . . . . |"
             ". . . F4 | . . A4 . | . . . C5 | . A4 . F4 | D4 . F4 . | Bb4 . . D5 | . . Db5 . | Bb4 . Db4 . |"
             "C4 . . F4 | . . A4 . | . . . . | . D4 F#4 A4 | Bb4 . . . | . . G4 . | F4 . . . | F4 . . . |", 96)
        line(x["str"], 8, "C4 - - - | - - - - | D4 - - - | - - - - | C4 - - - | - - - - | - - - - | - - - . |"
             "Bb3 - - - | - - - - | C4 - - - | - - - - | Bb3 - - - | - - - - | - - - - | - - - . |"
             "C4 - - - | - - - - | Eb4 - - - | - - - - | D4 - - - | - - - - | Db4 - - - | - - - - |"
             "C4 - - - | - - - - | C4 - - - | - - - - | Bb3 - - - | - - - . | A3 - - . | . . . . |", 74)
        w = x["whis"].set(0, "bend", WHISTLE_TUNE)
        line(w, 8, R + ". . . . | . . . . | . . . . | . C6^F5 - - |" + R + ". . . . | . . . . | . . . . | . E6>G5 - - |" + R * 4, 92)
        hits(x["ding"], 8, "." * 16 + "............x..." + "." * 16 + "............x..." + "." * 64, "A5", 70)

def section_B():
    x = s.section("B", 8); d = x["drums"]
    mel = ("D5 . . A4 | . . Bb4 . | A4 . G#4 . | A4 . . . |  E5 . . A4 | . . Bb4 . | A4 . . . | . . . . |"
           "F5 . . D5 | . . E5 . | F5 . E5 . | D5 . . . |  G5 . . D5 | . . F5 . | D5 . . . | . . . . |"
           "F5 . E5 . | D5 . . Bb4 | . . C5 . | D5 . . . |  C5 . Bb4 . | A4 . . F4 | . . G4 . | A4 . . . |"
           "B4 . C5 . | D5 . . F5 | . . E5 . | D5 . . . |  C5! . . . | . . . . | . . . . | . . . . |")
    line(x["pizz"], 8, mel, 108)
    head = mel[:mel.index("F5 . E5 . | D5 . . Bb4")]
    line(x["flute"], 8, head + "D6 - - - | - - - - | F6 - - - | E6 - D6 - |  C6 - - - | - - - - | A5 - - - | C6 - - - |"
         "B5 - - - | - - - - | D6 - - - | F6 - - - |  E6 - - - | - - - . | . . . . | . . . . |", 84, gate=.8)
    line(x["pizz"], 8, R * 4 + "Bb4 . . . | . . G4 . | . . . . | Bb4 . . . |  F4 . . . | . . D4 . | . . . . | F4 . . . |"
         "G4 . . . | . . D5 . | . . . . | B4 . . . |  E4 . . . | . . . . | . . . . | . . . . |", 88, voice=1)
    glock(x, 8, R + ". . . . | . . . . | . . . E6 | C#6 A5 . . |" + R + ". . . . | . . . . | . . . G5 | B5 D6 F6 . |"
          + ". . . . | . . . . | . . . . | . . F6? . |" + ". . . . | . . . . | . . . . | . . C6? . |" + R + ". . . . | . . . . | C5? D5? E5 F5 | G5 . G5 G#5 |", 98)
    line(x["bass"], 8, """D3 . . . | A2 . . . | D3 . . . | A2 . . . |  C#3 . . . | A2 . . . | C#3 . . . | . . A2 . |
                          C3 . . . | A2 . . . | C3 . . . | A2 . . . |  B2 . . . | G2 . . . | B2 . . . | . . B2 . |
                          Bb2 . . . | F2 . . Bb2 | . . F2 . | Bb2 . . . | A2 . . . | F2 . . A2 | . . F2 . | A2 . . . |
                          G2 . . . | D3 . . G2 | . . D3 . | B2 . . . |  C3! . . . | . . . . | . . . . | . C2 D2 E2 |""", 94)
    comp(x["pluck"], 8, "F3+A3+D4 F3+A3+D4 G3+A3+C#4 G3+A3+C#4 F3+A3+D4 F3+A3+D4 G3+B3+D4 F3+B3+D4 F3+Bb3+D4 F3+Bb3+D4 F3+A3+C4 F3+A3+C4 F3+B3+D4 F3+B3+D4 E3+Bb3+C4 .",
         "....x.......x..." * 4 + "....x.....x.x..." * 3 + "x...............", 80)
    answer(x, 8, R * 7 + ". . . . | C3^G2 - - - | - - . . | . . . . |")
    hits(d, 8, "x.......x......." * 4 + "x......x..x....." * 3 + "x...............", "kick", 78)
    hits(d, 8, "....x..o....x..." * 7 + "x...........x.x.", "clave", 58, voice=1)
    hits(x["hat"], 8, "..o...o...o...o." * 4 + "x.o.x.oox.o.x.oo" * 3 + "x...............", "F#2", 84)

def section_climb():
    x = s.section("climb", 8); d = x["drums"]
    climb = ("C6 . F5 . | . Bb5 . F5 | A5 . G#5 A5 | F5 - - . |" "D6 . F5 . | . C6 . F5 | Bb5 . A5 Bb5 | G5 - - . |"
             "Eb6 . G5 . | . D6 . G5 | C6 A5 C6 D6 | Eb6 . E6 . |" "F6! . C6 . | . A5 . C6 | F6! . . . | . . . . |")
    w = x["whis"].set(0, "bend", WHISTLE_TUNE).set(0, "vol", 116)
    line(w, 8, M1 + R + M3 + R + R * 4, 104, gate=.85)
    glock(x, 8, ". . . . | . . . . | . . . . | . . . . |" + ". . . F5 | . . A5 . | . C6 . A5 | F#5 . . . |" + R + ". . . G5 | . . Bb5 . | . E6 . C6 | Bb5 . . . |" + climb, 102)
    line(x["pizz"], 8, "F4 . . . | . . . . | . . . . | F4 . . . |" + R + "G4 . . . | . . . . | . . . . | E4 . . . |" + R
         + up(climb, -12), 90)
    answer(x, 8, R + ANS1C + R + ANS2C + R * 4)
    line(x["bass"], 8, "F2 . . F2 | . . C3 . | D3 . . C3 | . . A2 . |   F2 . . . | . . . . | . . . . | . . F#2 . |"
         "G2 . . G2 | . . D3 . | C3 . . C3 | . . E2 . |   C3 . . . | . . . . | . . . . | . . G2 . |"
         "A2 . . A2 | . . C3 . | F2 . . F2 | . . A2 . | Bb2 . . Bb2 | . . D3 . | G2 . . G2 | . . Bb2 . |"
         "C3 . . C3 | . . G2 . | F2 . . F2 | . . A2 . | F2 . F2 . | F2 . F2 . | F2! . . . | . . . . |", 98)
    comp(x["pluck"], 8, "A3+C4+F4 A3+C4+F4 . . Bb3+D4+G4 Bb3+C4+E4 . . A3+C4+F4 A3+C4+F4 Bb3+D4 Bb3+D4 C4+Eb4 C4+Eb4 C4+Eb4 C4+Eb4",
         "..x...x...x...x." + "." * 16 + "..x...x...x...x." + "." * 16 + "..x...x...x...x." * 2 + "..xo..xo..xo...." + "x.x.x.x.X.......", 78)
    hits(d, 8, "x.....x.x......." + "x..............." + "x.....x.x......." + "x............x.x" + "x.....x.x.....x." * 2 + "x.....x.x.....x." + "x...x...X.......", "kick", 106)
    hits(d, 8, "....x.......x..o" + "....x.......x..." + "....x.......x..o" + "....x.......x..." + "....x.......x..o" * 2 + "." * 32, "rim", 92, voice=1)
    hits(x["snare"], 8, "." * 64 + "o...o...o..oo..." + "o..oo...o..oo.oo" + "x.oox.oox.oox.oo" + "xoxoxoxoX.......", "Eb2", 88)
    hits(x["hat"], 8, "x.xox.x.x.xox.x." + "..x...x...x...x." + "x.xox.x.x.xox.x." + "..x...x...x...x." + "x.xox.x.x.xox.x." * 3 + "x.x.x.x.x.......", "F#2", 84)
    line(x["horn"], 8, R * 7 + ". . . . | . . . . | . . . . | F4 - . F4 |", 96)
    line(x["str"], 8, R * 4 + "F4 - - - | - - - - | - - - - | - - - . | F4 - - - | - - - - | G4 - - - | - - - . |"
         "G4 - - - | - - - - | A4 - - - | - - - . | C5 - - - | - - - - | F5 . . . | . . . . |", 92)
    x["str"].ramp("vol", 16, 31, 40, 78)

def section_summit():
    x = s.section("summit", 16); d = x["drums"]; x["bone"].set(0, "vibext", 4)
    line(x["whis"].set(0, "bend", WHISTLE_TUNE), 16, R * 15 + ". . . . | . . . . | . . Bb5>A4 - | - - - . |", 104)       # all the air goes out
    tune1 = ("D5 - - - | - - . F4 | C5 - - - | - - Bb4 A4 |  Bb4 - - - | - - . A4 | G4 - - - | - - . . |"
             "Eb5 - - - | - - . G4 | D5 - - - | - - C5 Bb4 |  C5 - - - | - - . A4 | F5 - - - | - - - . |"
             "D5 - - - | - - . F4 | D5 - - - | Eb5 - F5 - |  G5 - - - | - - . F5 | E5 - - - | - - G5 - |"
             "F5 - - - | - - . D5 | D5 - - - | - - C5 B4 |  C5 - - D5 | - - Eb5 - | A4 - - - | - - . F4 |")
    tune2 = ("D5 - - - | - - . F4 | C5 - - - | - - Bb4 A4 |  Bb4 - - - | - - . C5 | D5 - - - | - - . G4 |"
             "Eb5 - - - | - - . G4 | F5 - - - | - - Eb5 D5 |  Gb5 - - - | - - F5 Eb5 | C5 - - - | Eb5 - - . |"
             "F5 - - - | - - . D5 | F5 - - - | - - . . |  Bb5 - Db5 . | . Ab5 - Db5 | C6 - Eb5 . | . Bb5 - Eb5 |"
             "D6! - - - | - - - - | - - - - | - - . . |  Bb5 . . Bb5 | . . Bb5 . | . . . . | . . . . |")
    under = ("Bb4 - - - | - - . F4 | A4 - - - | - - G4 F4 |  G4 - - - | - - . A4 | Bb4 - - - | - - . G4 |"
             "G4 - - - | - - . Eb4 | Bb4 - - - | - - G4 - |  Bb4 - - - | - - - . | Ab4 - - - | C5 - - . |"
             "D5 - - - | - - . Bb4 | D5 - - - | - - . . |  Gb5 - Bb4 . | . F5 - Bb4 | Ab5 - C5 . | . G5 - C5 |"
             "F5! - - - | - - - - | - - - - | - - . . |  D5 . . D5 | . . D5 . | . . . . | . . . . |")
    line(x["horn"], 16, tune1 + under, 106, metre=.7, contour=.6)
    line(x["trum"], 16, R + ". . . . | . . . . | . . F4 F4 | Bb4 . D5 . |" + R + ". . . . | . . . . | . . F4 A4 | C5 . F5 . |" + R * 3
         + ". . . . | . . . . | . . F4 F4 | A4 . C5 . |" + tune2, 100, metre=.7)
    line(x["bone"], 16, "F3 - - - | - - - - | - - - - | - - - . |  G3 - - - | - - - . | Bb3 - - - | - - - . |"
         "Bb3 - - - | - - - . | G3 - - - | - - - . |  A3 - - - | - - - . | C4 - - - | - - - . |"
         "Bb3 - - - | - - - - | - - - - | - - - . |  Bb3 - - - | - - - . | C4 - - - | - - - . |"
         "D4 - - - | - - - . | B3 - - - | - - . . |  C4 - - - | - - - . | Eb4 - - - | - - - . |"
         "D4 - - - | - - - . | C4 - - - | - - - . |  Bb3 - - - | - - - . | G3 - - - | - - - . |"
         "Bb3 - - - | - - - . | Bb3 - - - | - - - . |  Bb3 - - - | - - - . | Ab3 - - - | C4 - - . |"
         "Bb3 - - - | - - - . | Bb3 - - - | - - - . |  Gb3 - . Gb3 | - . Gb3 . | Ab3 - . Ab3 | - . Ab3 . |"
         "Bb3 - - - | - - - - | - - - - | - - . . |  F3 . . F3 | . . F3 . | . . . . | . . . . |", 84, metre=.4)
    glock(x, 16, R + ". . . . | . . . . | . . . . | . . . . |" + R + ". . . . | . . . . | . . . . | . . . . |"
          + "D6? . F5? . | . C6? . F5? | Bb5? . A5? Bb5? | F5? - - . |" + R + R + R
          + "D6 . F5 . | . C6 . F5 | A5 . G5 A5 | F5 - - . |" ". . . . | . . D6 . | F6 . D6 . | . . . . |"
          "Eb6 . G5 . | . D6 . G5 | C6 . Bb5 C6 | G5 - - . |" ". . . . | . . Eb6 . | Gb6 . Eb6 . | . . . . |"
          + "F6 . . . | . . D6 . | . . . . | . D6 Eb6 E6 |" + "Bb5 . Db5 . | . Ab5 . Db5 | C6 . Eb5 . | . Bb5 . Eb5 |" + "D6 . F5 . | . C6 . F5 | Bb5 . A5 Bb5 | F6! - - . |" + "Bb5 . . Bb5 | . . Bb5 . | . . . . | . . . . |", 100, ring=0)
    line(x["bass"], 16, """Bb2 . . Bb2 | . . F2 . | A2 . . A2 | . . F2 . |  G2 . . G2 | . . D3 . | G2 . . . | F2 . . . |
                           Eb3 . . Eb3 | . . Bb2 . | G2 . . G2 | . . Bb2 . |  F2 . . F2 | . . C3 . | F2 . G2 . | A2 . C3 . |
                           D3 . . D3 | . . Bb2 . | D3 . . Bb2 | . . D3 . |  Eb3 . . Eb3 | . . Bb2 . | E3 . . E3 | . . C3 . |
                           F3 . . F3 | . . D3 . | G2 . . G2 | . . B2 . |  C3 . . C3 | . . G2 . | F2 . G2 . | A2 . F2 . |
                           Bb2 . . . | F2 . . F2 | A2 . . . | F2 . . . |  G2 . . . | D3 . . D3 | G2 . . . | F2 . . . |
                           Eb3 . . . | Bb2 . . Bb2 | G2 . . . | Bb2 . . . |  Eb3 . . . | Gb2 . . Gb2 | Ab2 . . . | C3 . . . |
                           F2 . . . | Bb2 . . Bb2 | D3 . . . | F2 . . . |  Gb2 . . Gb2 | . . Gb2 . | Ab2 . . Ab2 | . . Ab2 . |
                           Bb2 . . F2 | . . D3 . | Bb2 . . F2 | . . D2 . |  Bb2 . . Bb2 | . . Bb2 . | . . . . | . . . . |""", 104)
    comp(x["pluck"], 16, """F4+Bb4 C4+F4 G4+Bb4 G4+Bb4 G4+Bb4 G4+Bb4 F4+A4 Eb4+A4  F4+Bb4 F4+Bb4 G4+Bb4 G4+Bb4 F4+Bb4 F4+G4 G4+C5 Eb4+A4
         F4+Bb4 C4+F4 G4+Bb4 G4+Bb4 G4+Bb4 G4+Bb4 Gb4+Bb4 Gb4+Ab4  F4+Bb4 F4+Bb4 . . F4+Bb4 F4+Bb4 D4+Bb4 .""",
         "..x...x...x...x." * 7 + "..x...x..xx.x.x." + "..x...x...x...x." * 5 + "." * 16 + "..x..x..x..x..x." + "x..x..x.........", 92)
    # strings: two inner lines at first, then one line that soars over the trumpet and ends on top
    line(x["str"], 16, "D4+Bb4 - - - | - - - . | C4+A4 - - - | - - . . |  D4+G4 - - - | - - - - | - - - - | - - - . |"
         "Eb4+Bb4 - - - | - - - . | D4+G4 - - - | - - - . |  C4+F4 - - - | - - - . | Eb4+A4 - - - | - - - . |"
         "F4+Bb4 - - - | - - - - | - - - - | - - - . |  Eb4+Bb4 - - - | - - - . | G4+C5 - - - | - - - . |"
         "F4+Bb4 - - - | - - - . | F4+G4 - - - | - - - . |  Eb4+G4 - - - | - - - . | Eb4+C5 - - - | - - - . |"
         "Bb5 - - - | - - - - | A5 - - - | - - G5 F5 |  G5 - - - | - - - - | F5 - - - | - - D5 - |"
         "G5 - - - | - - - - | Bb5 - - - | - - - . |  Bb5 - - - | - - - - | Ab5 - - - | - - - . |"
         "D6 - - - | - - - - | - - - - | - - - . |  Db6 - - - | - - - . | Eb6 - - - | - - - . |"
         "F6 - - - | - - - - | - - - - | - - . . |  F5 . . F5 | . . F5 . | . . . . | . . . . |", 82, metre=.4, contour=.2)
    x["str"].ramp("vol", 0, 12, 58, 74).ramp("vol", 60, 63, 74, 58, 5)
    x["horn"].set(52, "vol", 84); x["trum"].set(52, "vol", 84); x["bass"].set(52, "vol", 108)        # everybody at once: leave room below full scale
    hits(d, 16, "x.......x..x...." * 2 + "x.......x..x...." + "x.......x......." + "x.......x..x...." * 3 + "x.......x.....x."
         + "x.......x..x...." * 5 + "x..x..x.x..x..x." + "x.......x......." + "x..x..x.........", "kick", 96)
    hits(d, 16, "..x...x...x...x." * 8 + "......x.......x." * 5 + "x..x..x.x..x..x." + "......x.......x." + "x..x..x.........", "tamb", 74, voice=1)
    A_, B_ = "o...x..oo...x.oo", "o...x..oo.oox.xx"
    hits(x["snare"], 16, A_ + B_ + A_ + "o...x..oox.xx.xx" + A_ + B_ + A_ + "x.oox.oox.x.xoxo" + A_ + B_ + A_ + B_
         + "o...x..oo...xoxx" + "x..x..x.x..x..x." + "xo.oxo.oxoxoxoxo" + "x..x..x.........", "Eb2", 88)
    hits(x["cym"], 16, "x..............." + "." * 112 + "x..............." + "." * 80 + "x..............." + "X..x..x.........", "C#3", 96)

def section_turn():
    x = s.section("turn", 4); d = x["drums"]
    w = x["whis"].set(0, "bend", WHISTLE_TUNE)
    answer(x, 4, ". . . . | . . . . | F3^C3 - - - | - . . . |" + ". . . . | . . . . | E3 . C3>F2 - | - - - . |" + R + R)
    line(x["bass"], 4, "F2 . . F2 | . . C3 . | . . . . | . . . . | C3 . . C3 | . . G2 . | . . . . | . . . . |"
         "F2 . . F2 | . . C3 . | D3 . . C3 | . . A2 . | G2 . . G2 | . . D3 . | C3 . . C3 | . C2 D2 E2 |", 94)
    line(x["pizz"], 4, "C4 . . F4 | . . A4 . | . . . . | . . . . | C4 . . E4 | . . G4 . | . . . . | . . . . |"
         "C4 . . F4 | . . D4 . | C4 . . . | . . . . | D4 . . F4 | . . G4 . | E4 . . . | . . . . |", 86)
    comp(x["pluck"], 4, ". . . . A3+C4+F4 A3+D4+F4 Bb3+D4+F4 Bb3+C4+E4", "." * 32 + "..x...x...x...x." * 2, 76)
    glock(x, 4, R * 3 + ". . . . | . . . . | . . E5? F5 | F#5 . G5 G#5 |", 100)
    hits(d, 4, "x..............." * 2 + "x.......x......." + "x.......x..x..x.", "kick", 86)
    hits(d, 4, "....x.......x..." * 3 + "....x.......x.x.", "rim", 74, voice=1)
    hits(x["hat"], 4, "..o...o...o...o." * 2 + "..x...x...x...x." * 2, "F#2", 74)

section_intro(); section_A("A", False); section_A("A2", True); section_B(); section_climb(); section_summit(); section_turn()
s.play("intro", "A", "A2", "B", "climb", "summit", "turn", loop="A")

if __name__ == "__main__":
    export(s, "sss")          # writes src/audio/custom/sss.inc.c; `check.py sss` measures it
