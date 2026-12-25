#!/usr/bin/env python3
"""m64lib - compose, assemble, decode, trace and render Super Mario 64 (US) .m64 sequences for Ghostship.

  python3 m64lib.py banks [--full]              bank / instrument / drum table from sm64.o2r
  python3 m64lib.py extract SEQNAME out.m64     pull a vanilla sequence out of the archive
  python3 m64lib.py disasm FILE|SEQNAME         full disassembly
  python3 m64lib.py verify FILE|SEQNAME ...     structural parse + byte round trip + timing trace
  python3 m64lib.py trace FILE|SEQNAME          note list (channel, tick, pitch, dur, vel, inst)
  python3 m64lib.py render FILE|SEQNAME out.wav --banks 22 [--seconds 60] [--vol 75] [--preset 0] [--solo CH]
  python3 m64lib.py stats out.wav               level / clipping / loudness numbers

The renderer runs the game's own C engine (render/libm64eng.dylib, built by render/build.sh from src/audio/*.c),
so what it writes is what the game plays (music player only, no SFX, Master/Music volume 100).
"""
import ctypes, io, math, os, re, struct, sys, wave, zipfile
from collections import defaultdict
from contextlib import contextmanager

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.environ.get("GHOSTSHIP", os.path.dirname(os.path.dirname(HERE)))
O2R = os.environ.get("SM64_O2R", REPO + "/build-cmake/sm64.o2r")
TPB = 48                      # ticks ("tatums") per quarter note
HDR = 0x40                    # OTR resource header size

# ------------------------------------------------------------------------------------------------ archive

class R:
    def __init__(s, d, p=0): s.d, s.p = d, p
    def g(s, f):
        v = struct.unpack_from("<" + f, s.d, s.p); s.p += struct.calcsize("<" + f); return v[0] if len(v) == 1 else v
    def s(s):
        n = s.g("I"); v = s.d[s.p:s.p + n]; s.p += n; return v.decode()

_zip = None
def archive():
    global _zip
    if _zip is None: _zip = zipfile.ZipFile(O2R)
    return _zip

class Sound:
    __slots__ = ("sample", "tuning")
    def __init__(s, a, b): s.sample, s.tuning = a, b
class Inst:
    lo = med = hi = None
class Drum: pass
class Bank: pass

def _env(r):
    return [r.g("hh") for _ in range(r.g("I"))]

def load_bank(path):
    r = R(archive().read(path), HDR); b = Bank(); b.name = path.split("/")[-1]; b.id = r.g("I"); b.insts = []; b.drums = []
    for i in range(r.g("I")):
        if not r.g("B"): b.insts.append(None); continue
        n = Inst(); n.release = r.g("B"); n.rlo = r.g("B"); n.rhi = r.g("B"); n.env = _env(r); f = r.g("I")
        n.lo = Sound(r.s(), r.g("f")) if f & 1 else None
        n.med = Sound(r.s(), r.g("f")) if f & 2 else None
        n.hi = Sound(r.s(), r.g("f")) if f & 4 else None
        b.insts.append(n)
    for i in range(r.g("I")):
        d = Drum(); d.release = r.g("B"); d.pan = r.g("B"); d.env = _env(r); d.sample = r.s(); d.tuning = r.g("f"); b.drums.append(d)
    assert r.p == len(r.d), (path, r.p, len(r.d))
    return b

_banks = None
def banks():
    """{id: Bank} for all 38 vanilla banks."""
    global _banks
    if _banks is None:
        _banks = {}
        for n in archive().namelist():
            if n.startswith("sound/banks/"):
                b = load_bank(n); _banks[b.id] = b
    return _banks

def bank_id(x):
    """'22', '14_piranha_music_box', 0x22 -> 0x22"""
    if isinstance(x, int): return x
    for b in banks().values():
        if b.name == x or b.name.split("_")[0].upper() == str(x).upper(): return b.id
    raise KeyError(x)

class Sample: pass
_samples = {}
def load_sample(path):
    path = path.replace("__OTR__", "")
    if path in _samples: return _samples[path]
    r = R(archive().read(path), HDR); s = Sample(); s.path = path
    s.start, s.end, s.count, s.pad = r.g("IIII"); n = r.g("I"); s.state = [r.g("h") for _ in range(n)]
    s.order, s.npred = r.g("ii"); n = r.g("I"); s.book = [r.g("h") for _ in range(n)]
    n = r.g("i"); s.data = r.d[r.p:r.p + n]; _samples[path] = s
    return s

def decode_vadpcm(s):
    """Sample -> list of s16 (one shot, no loop). 9-byte frames, 16 samples, order-2 predictor."""
    out = []; p1 = p2 = 0; clamp = lambda v: -32768 if v < -32768 else 32767 if v > 32767 else v
    for f in range(0, len(s.data) - 8, 9):
        h = s.data[f]; sh = h >> 4; b = s.book[(h & 15) * 16:(h & 15) * 16 + 16]; t1, t2 = b[:8], b[8:]
        ns = []
        for c in s.data[f + 1:f + 9]:
            for v in (c >> 4, c & 15): ns.append((v - 16 if v > 7 else v) << sh)
        for k in (0, 8):
            ins = ns[k:k + 8]; res = []
            for j in range(8):
                acc = t1[j] * p2 + t2[j] * p1 + (ins[j] << 11)
                for q in range(j): acc += t2[j - q - 1] * ins[q]
                res.append(clamp(acc >> 11))
            p2, p1 = res[6], res[7]; out += res
    return out

def seq_names():
    return sorted(n.split("/")[-1] for n in archive().namelist() if n.startswith("sound/sequences/"))

def load_seq(name):
    """vanilla sequence -> (id, [bank ids], m64 bytes)"""
    r = R(archive().read("sound/sequences/" + name), HDR); i = r.g("I"); bs = [r.s() for _ in range(r.g("I"))]; n = r.g("I")
    return i, [bank_id(b.split("/")[-1]) for b in bs], r.d[r.p:r.p + n]

# ------------------------------------------------------------------------------------------------ pitch names

_NN = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
NAMES = ["C", "C#", "D", "Eb", "E", "F", "F#", "G", "Ab", "A", "Bb", "B"]
def midi(n):
    """'C4' -> 60. Accepts C#4, Bb3, E-1 or an int (returned unchanged)."""
    if isinstance(n, int): return n
    m = re.fullmatch(r"([A-Ga-g])([#b]*)(-?\d+)", n)
    if not m: raise ValueError(f"bad note name {n!r}")
    return _NN[m[1].upper()] + m[2].count("#") - m[2].count("b") + 12 * (int(m[3]) + 1)
def name(m): return f"{NAMES[m % 12]}{m // 12 - 1}"
# sounding pitch minus written pitch in semitones, MEASURED through the engine (all other pitched samples: 0)
SOUND_OCT = {"03_human_whistle": 24, "17_trumpet": 12, "39_sitar_2": 12, "40_bell": 12, "41_pan_flute": 12, "48_steel_drum": 12, "1C": 12,
             "05_acoustic_bass": -12, "2D_trombone": -12, "35_gospel_organ": -12, "31_rarefaction-convolution": -12, "1D": -12, "00_organ_1": -12,
             "18_timpani": -12, "29_orchestra_hit": -12}
SEMI0 = 21                    # m64 semitone 0 = A0 = MIDI 21, so semitone 39 = C4 = sample played at its tuning

# ------------------------------------------------------------------------------------------------ low level assembler

class Asm:
    """Byte emitter with labels. 16-bit big-endian absolute offsets."""
    def __init__(s): s.b = bytearray(); s.lab = {}; s.fix = []
    def u8(s, *v):
        for x in v:
            if not -128 <= x <= 255: raise ValueError(f"u8 out of range {x}")
            s.b.append(x & 255)
    def u16(s, v): s.b += struct.pack(">H", v & 0xFFFF)
    def var(s, v, long=False):
        if not 0 <= v <= 0x7FFF: raise ValueError(f"delay out of range {v}")
        if v > 0x7F or long: s.u16(v | 0x8000)
        else: s.b.append(v)
    def ref(s, l): s.fix.append((len(s.b), l)); s.u16(0)
    def label(s, l): s.lab[l] = len(s.b)
    def link(s):
        if len(s.b) > 0xFFFF: raise ValueError("sequence larger than 64 KiB")
        for p, l in s.fix: s.b[p:p + 2] = struct.pack(">H", s.lab[l])
        return bytes(s.b)

# ------------------------------------------------------------------------------------------------ composer DSL

def dur(tok):
    """'4' quarter, '8.' dotted eighth, '8t' triplet eighth, '4+16' sum, '12T' = 12 raw ticks. -> ticks"""
    if isinstance(tok, (int, float)): return int(round(tok * TPB))          # number = beats
    t = 0
    for p in tok.split("+"):
        m = re.fullmatch(r"(\d+)T", p)
        if m: t += int(m[1]); continue
        m = re.fullmatch(r"(\d+)(t?)(\.*)", p)
        if not m: raise ValueError(f"bad duration {tok!r}")
        x = 4 * TPB / int(m[1])
        if m[2]: x = x * 2 / 3
        y = x
        for _ in m[3]: y /= 2; x += y
        if abs(x - round(x)) > 1e-6: raise ValueError(f"duration {tok} is not a whole number of ticks")
        t += int(round(x))
    return t

class Voice:
    """One layer: list of (tick, dur, midi|None, vel, gate, slide)"""
    def __init__(s): s.ev = []; s.t = 0

class Track:
    """One channel in one section. Up to 4 voices (layers); a chord uses voices 0..n-1 of the `voice` base."""
    def __init__(s, sec, inst):
        s.sec, s.inst = sec, inst; s.v = [Voice() for _ in range(4)]; s.auto = []; s.vel = 90; s.gate = 1.0; s.len = dur("4"); s.base = 0; s.tr = 0
    def voice(s, n): s.base = n; return s
    def rewind(s, beat=0.0): s.v[s.base].t = int(round(beat * TPB)); return s
    def _put(s, ps, d, vel=None, gate=None, slide=None):
        t = s.v[s.base].t
        for i, p in enumerate(ps):
            if s.base + i > 3: raise ValueError(f"{s.inst.name}: more than 4 layers")
            v = s.v[s.base + i]
            if v.ev and v.ev[-1][0] + v.ev[-1][1] > t: raise ValueError(f"{s.inst.name}: voice {s.base+i} overlaps at beat {t/TPB}")
            v.ev.append([t, d, p, s.vel if vel is None else vel, s.gate if gate is None else gate, slide])
        s.v[s.base].t = t + d
        return s
    def note(s, p, d, vel=None, gate=None, slide=None): return s._put([s.key(p) if p is not None else None], dur(d), vel, gate, slide) if p is not None else s.rest(d)
    def chord(s, ps, d, vel=None, gate=None): return s._put([s.key(p) for p in ps], dur(d), vel, gate)
    def rest(s, d): s.v[s.base].t += dur(d); return s
    def key(s, p):
        if isinstance(p, str) and s.inst.drums:
            if p in s.inst.drums: return s.inst.drums[p]
            raise ValueError(f"{s.inst.name}: unknown drum {p!r}, have {list(s.inst.drums)}")
        return midi(p) + s.tr
    def play(s, text):
        """MML-ish text. Tokens: C#5/8  r/4  [C4 E4 G4]/2.  C5/4!(accent) C5?/8(ghost)  v96  g80(gate %)  o+12(transpose)
        C5~/8 = tie into the next token's duration (same pitch), |  = bar check (only positions on a barline allowed)."""
        toks = re.findall(r"\[[^\]]*\][^\s]*|\S+", text); tie = 0
        for k in toks:
            if k == "|":
                if s.v[s.base].t % s.sec.bar: raise ValueError(f"{s.inst.name}/{s.sec.name}: '|' at beat {s.v[s.base].t/TPB:.3f} is not a barline (bar={s.sec.bar/TPB} beats)")
                continue
            if re.fullmatch(r"v\d+", k): s.vel = int(k[1:]); continue
            if re.fullmatch(r"g\d+", k): s.gate = int(k[1:]) / 100; continue
            m = re.fullmatch(r"o([+-]?\d+)", k)
            if m: s.tr = int(m[1]); continue
            m = re.fullmatch(r"(\[[^\]]*\]|[^/!?~]+)([!?]?)(~?)(?:/([0-9tT.+]+))?([!?]?)(~?)", k)
            if not m: raise ValueError(f"bad token {k!r}")
            acc, ti = m[2] or m[5], m[3] or m[6]
            if m[4]: s.len = dur(m[4])
            d = s.len
            if ti: tie += d; continue
            d += tie; tie = 0
            v = s.vel if not acc else min(127, int(s.vel * 1.2)) if acc == "!" else int(s.vel * 0.65)
            body = m[1]
            if body == "r": s.v[s.base].t += d
            elif body[0] == "[": s._put([s.key(x) for x in body[1:-1].split()], d, v)
            else: s._put([s.key(body)], d, v)
        if tie: raise ValueError("dangling tie")
        return s
    def grid(s, key, pattern, step="16", vel=None, voice=None):
        """Step pattern on its own voice: 'x' hit, 'X' accent, 'o' ghost, '.' rest; spaces and | ignored."""
        if voice is not None: s.base = voice
        st = dur(step); vel = vel or s.vel; pat = re.sub(r"[\s|]", "", pattern); i = 0
        while i < len(pat):
            c = pat[i]; j = i + 1
            while j < len(pat) and pat[j] == ".": j += 1
            if c == ".": s.v[s.base].t += st * (j - i)
            else: s._put([s.key(key)], st * (j - i), {"x": vel, "X": min(127, int(vel * 1.2)), "o": int(vel * 0.65)}[c])
            i = j
        return s
    # channel automation, in beats from the section start
    def set(s, beat, what, val): s.auto.append((int(round(beat * TPB)), what, val)); return s
    def ramp(s, what, b0, b1, v0, v1, steps=None):
        n = steps or max(1, int(abs(v1 - v0) // 3) or 1)
        for i in range(n + 1): s.set(b0 + (b1 - b0) * i / n, what, int(round(v0 + (v1 - v0) * i / n)))
        return s

class Instrument:
    """Channel settings shared by every section. drums={'name': semitone} makes it a percussion channel."""
    def __init__(s, song, nm, ch, inst=0, bank=0, vol=100, pan=64, reverb=0, transpose=0, prio=3, drums=None, vib=None, env=None, release=None, policy=None, wave=None, panmix=None, concert=True):
        """inst = index in the bank; bank = index in song.banks. vol/pan 0-127, reverb 0-127, prio 2-15 (higher steals notes).
        vib=(rate, extent, delay); env=[(delay_240Hz, level 0-32767), ..., (-1, 0)] ends with hang (-1); release = setdecayrelease byte (bigger = faster).
        concert=True: the notes you write are the pitches you hear (compensates SOUND_OCT). False = raw m64 pitch. transpose is in semitones, on top."""
        bk = None if drums or wave is not None else banks()[song.banks[bank]].insts[inst]; s.off = 12 if wave is not None and concert else 0   # synthetic waves sound an octave up [measured]
        if bk:
            sm = _short((bk.med or bk.lo or bk.hi).sample).split("/")[-1]; s.off = SOUND_OCT.get(sm, 0) if concert else 0; s.zones = bk
        s.song, s.name, s.ch, s.inst, s.bank, s.vol, s.pan, s.reverb, s.transpose = song, nm, ch, inst, bank, vol, pan, reverb, transpose
        s.prio, s.drums, s.vib, s.env, s.release, s.policy, s.wave, s.panmix = prio, drums, vib, env, release, policy, wave, panmix

class Section:
    def __init__(s, song, nm, bars, beats): s.song, s.name, s.bar = song, nm, int(beats * TPB); s.len = int(round(bars * s.bar)); s.tr = {}; s.tempo = []
    def set_tempo(s, beat, bpm):
        """tempo change; it stays in force in later sections, so also set it back (e.g. at beat 0 of the loop section)"""
        s.tempo.append((int(round(beat * TPB)), int(bpm))); return s
    def __getitem__(s, inst):
        if isinstance(inst, str): inst = s.song.inst[inst]
        if inst.name not in s.tr: s.tr[inst.name] = Track(s, inst)
        return s.tr[inst.name]

class Song:
    """Tracker-style song: instruments (channels 0-15), sections (all channels, fixed length), an order list and a loop point."""
    def __init__(s, tempo=120, banks=("22",), beats=4, volume=75, transpose=0, reserve=0, mute="pause", variation=None):
        """volume: seq_setvol 0-127; MUST equal the sBackgroundMusicDefaultVolume entry of the sequence (vanilla 65-85).
        mute: what the pause menu does. "pause" = script stops (vanilla courses), "soften" = keeps playing quieter (vanilla castle)."""
        s.mute = mute
        s.variation = variation    # instrument names that remain when started as (SEQ_X | SEQ_VARIATION), like SEQ_LEVEL_WATER in SA
        s.tempo, s.banks, s.beats, s.volume, s.transpose, s.reserve = tempo, [bank_id(b) for b in banks], beats, volume, transpose, reserve
        s.inst = {}; s.sec = {}; s.order = []; s.loop = None
    def instrument(s, nm, inst=0, **kw):
        ch = kw.pop("ch", len(s.inst))
        if ch > 15: raise ValueError("only 16 channels")
        b = kw.get("bank", 0); bk = banks()[s.banks[b]]
        if kw.get("drums"): 
            for k, d in kw["drums"].items():
                if d >= len(bk.drums): raise ValueError(f"bank {bk.name} has only {len(bk.drums)} drums ({k}={d})")
        elif kw.get("wave") is None and (inst >= len(bk.insts) or bk.insts[inst] is None): raise ValueError(f"bank {bk.name} has no instrument {inst}")
        s.inst[nm] = i = Instrument(s, nm, ch, inst, **kw); return i
    def section(s, nm, bars, beats=None): s.sec[nm] = x = Section(s, nm, bars, beats or s.beats); return x
    def play(s, *order, loop=None):
        """order of section names; loop = name (first occurrence) or index to loop back to, None = play once"""
        s.order = list(order); s.loop = s.order.index(loop) if isinstance(loop, str) else loop; return s
    def ticks(s): return sum(s.sec[n].len for n in s.order)
    def seconds(s): return s.ticks() / TPB / s.tempo * 60
    # -- assembly
    def _layer(s, a, tr, v, L):
        inst = tr.inst; t = 0; last = None; tpose = 0; base = 0 if inst.drums else SEMI0
        for e in sorted(v.ev, key=lambda e: e[0]):
            st, d, p, vel, gate, slide = e
            if st + d > L: raise ValueError(f"{inst.name}/{tr.sec.name}: note at beat {st/TPB} runs past the section end")
            if d <= 0 or not 1 <= vel <= 127: raise ValueError(f"{inst.name}/{tr.sec.name}: bad dur/vel {d}/{vel}")
            if st > t: a.u8(0xC0); a.var(st - t); t = st
            sem = p - base - (0 if inst.drums else inst.off)       # channel transpose is added by the engine
            if not inst.drums and inst.wave is None:
                w = sem + inst.transpose + s.transpose; z = inst.zones
                snd = z.lo if z.lo and w < z.rlo else z.hi if z.hi and w > z.rhi else z.med
                if snd and snd.tuning * 2 ** ((w - 39) / 12) >= 4: raise ValueError(f"{inst.name}: {name(p)} is above this sample's top note ({name(int(39 + 12 * math.log2(4 / snd.tuning) - 1e-6) + 21 + inst.off - inst.transpose - s.transpose)})")
            if inst.drums:
                if not 0 <= sem < 64: raise ValueError(f"drum index {sem}")
            else:
                if not 0 <= sem - tpose < 64:
                    tpose = 0 if 0 <= sem < 64 else ((sem - 40) // 12) * 12; a.u8(0xC2, tpose & 255)
                if not 0 <= sem - tpose < 64 or not 0 <= sem + inst.transpose + s.transpose < 128: raise ValueError(f"{inst.name}: pitch {name(p)} out of range")
            if slide: a.u8(0xC7, slide[0]); a.u8((midi(slide[1]) - SEMI0 - inst.off - tpose) & 255); a.u8(slide[2]) if slide[0] & 0x80 else a.var(slide[2])
            g = max(0, min(255, int(round((1 - gate) * 256)))); sem -= tpose
            if d == last: a.u8(0x80 | sem, vel, g)
            elif g == 0: a.u8(0x40 | sem); a.var(d); a.u8(vel)
            else: a.u8(sem); a.var(d); a.u8(vel, g)
            last = d; t += d
        if t < L: a.u8(0xC0); a.var(L - t)
        a.u8(0xFF)
    _AUTO = {"vol": 0xDF, "pan": 0xDD, "reverb": 0xD4, "bend": 0xD3, "inst": 0xC1, "vibext": 0xD8, "vibrate": 0xD7, "volscale": 0xE0}
    def build(s):
        if not s.order: raise ValueError("call song.play(...) first")
        a = Asm(); mask = 0
        for i in s.inst.values(): mask |= 1 << i.ch
        if s.mute == "soften": a.u8(0xD3, 0x20, 0xD5, 0x28)   # seq_setmutebhv soften, seq_setmutescale 40 (as level_inside_castle)
        else: a.u8(0xD3, 0x80)                                # seq_setmutebhv stop script (as every other vanilla track)
        a.u8(0xDB, s.volume); a.u8(0xDD, s.tempo)
        if s.transpose: a.u8(0xDF, s.transpose)
        if s.reserve: a.u8(0xF2, s.reserve)
        if s.variation:
            a.u8(0xD7); a.u16(sum(1 << s.inst[v].ch for v in s.variation)); a.u8(0x80, 0xF9); a.ref("VAR")     # getvariation, bltz
        a.u8(0xD7); a.u16(mask); a.label("VAR")
        for i, nm in enumerate(s.order):
            if s.loop == i: a.label("LOOP")
            for tn, tr in s.sec[nm].tr.items(): a.u8(0x90 | tr.inst.ch); a.ref(("ch", nm, tn))
            t = 0
            for at, bpm in sorted(s.sec[nm].tempo) + [(s.sec[nm].len, None)]:
                while at > t: d = min(at - t, 0x7FFF); a.u8(0xFD); a.var(d); t += d
                if bpm is not None: a.u8(0xDD, bpm)
        if s.loop is not None: a.u8(0xFB); a.ref("LOOP")
        a.u8(0xD6); a.u16(mask); a.u8(0xFF)
        for nm in dict.fromkeys(s.order):
            sec = s.sec[nm]
            for tn, tr in sec.tr.items():
                i = tr.inst; a.label(("ch", nm, tn))
                a.u8(0xC4)                        # large notes: every note carries velocity and gate
                if len(s.banks) > 1: a.u8(0xC6, i.bank)
                a.u8(0xC1, 0x7F if i.drums else i.wave if i.wave is not None else i.inst)
                a.u8(0xDF, i.vol, 0xDD, i.pan, 0xD4, i.reverb, 0x60 | i.prio)
                if i.drums or i.panmix is not None: a.u8(0xDC, i.panmix if i.panmix is not None else 0)   # drums: use each drum's own pan
                if i.transpose: a.u8(0xDB, i.transpose)
                if i.policy is not None: a.u8(0xD1, i.policy)
                if i.env: a.u8(0xDA); a.ref(("env", i.name))
                if i.release is not None: a.u8(0xD9, i.release)
                a.u8(0xD3, 0)
                if i.vib: a.u8(0xD7, i.vib[0], 0xD8, i.vib[1], 0xE3, i.vib[2])
                used = [k for k in range(4) if tr.v[k].ev]
                for k in used: a.u8(0x90 | k); a.ref(("ly", nm, tn, k))
                t = 0
                for at, what, val in sorted(tr.auto, key=lambda x: x[0]):
                    if at > sec.len: raise ValueError("automation past section end")
                    if at > t: a.u8(0xFD); a.var(at - t); t = at
                    a.u8(s._AUTO[what], val)
                left = sec.len - t
                while left: d = min(left, 0x7FFF); a.u8(0xFD); a.var(d); left -= d
                a.u8(0xFF)
                for k in used: a.label(("ly", nm, tn, k)); s._layer(a, tr, tr.v[k], sec.len)
        if len(a.b) & 1: a.u8(0xFF)
        for i in s.inst.values():
            if i.env:
                a.label(("env", i.name))
                for d, v in i.env: a.u16(d); a.u16(v)
        a.u8(0xFF); return a.link()
    def to_c(s, sym):
        """C source: `u8 sym[]` + `u8 sym_banks[]` (bank order = chan_setbank index)"""
        return c_array(sym, s.build()) + f"u8 {sym}_banks[] = {{ {', '.join('0x%02X' % b for b in s.banks)} }};\n"
    def render(s, out=None, seconds=None, **kw):
        kw.setdefault("vol", s.volume); return render(s.build(), s.banks, out, seconds or s.seconds() + 4, **kw)

def c_array(sym, data):
    t = f"u8 {sym}[] = {{\n"
    for i in range(0, len(data), 16): t += "    " + " ".join(f"0x{b:02X}," for b in data[i:i + 16]) + "\n"
    return t + "};\n"

# ------------------------------------------------------------------------------------------------ decoder (static)

# kind -> opcode -> (name, args) ; b=u8 s=s8 v=var h=u16 S/C/L = pointer to seq/channel/layer code, T=table pointer, E=envelope, P=raw pointer
_FLOW = {0xFF: ("end", ""), 0xFC: ("call", "@"), 0xFB: ("jump", "@"), 0xF8: ("loop", "b"), 0xF7: ("loopend", "")}
_SEQ = {**_FLOW, 0xFE: ("delay1", ""), 0xFD: ("delay", "v"), 0xFA: ("beqz", "@"), 0xF9: ("bltz", "@"), 0xF5: ("bgez", "@"), 0xF2: ("reservenotes", "b"),
        0xF1: ("unreservenotes", ""), 0xDF: ("transpose", "s"), 0xDE: ("transposerel", "s"), 0xDD: ("settempo", "b"), 0xDC: ("addtempo", "s"),
        0xDB: ("setvol", "b"), 0xDA: ("changevol", "s"), 0xD7: ("initchannels", "h"), 0xD6: ("disablechannels", "h"), 0xD5: ("setmutescale", "s"),
        0xD4: ("mute", ""), 0xD3: ("setmutebhv", "b"), 0xD2: ("setshortnotevelocitytable", "P"), 0xD1: ("setshortnotedurationtable", "P"),
        0xD0: ("setnoteallocationpolicy", "b"), 0xCC: ("setval", "b"), 0xC9: ("bitand", "b"), 0xC8: ("subtract", "b")}
_SEQN = {0x00: ("testchdisabled", ""), 0x50: ("subvariation", ""), 0x70: ("setvariation", ""), 0x80: ("getvariation", ""), 0x90: ("startchannel", "C")}
_CH = {**_FLOW, 0xFE: ("delay1", ""), 0xFD: ("delay", "v"), 0xF3: ("hang", ""), 0xF6: ("break", ""), 0xFA: ("beqz", "@"), 0xF9: ("bltz", "@"), 0xF5: ("bgez", "@"),
       0xF2: ("reservenotes", "b"), 0xF1: ("unreservenotes", ""), 0xE4: ("dyncall", ""), 0xE3: ("setvibratodelay", "b"), 0xE2: ("setvibratoextentlinear", "bbb"),
       0xE1: ("setvibratoratelinear", "bbb"), 0xE0: ("setvolscale", "b"), 0xDF: ("setvol", "b"), 0xDE: ("freqscale", "h"), 0xDD: ("setpan", "b"),
       0xDC: ("setpanmix", "b"), 0xDB: ("transpose", "s"), 0xDA: ("setenvelope", "E"), 0xD9: ("setdecayrelease", "b"), 0xD8: ("setvibratoextent", "b"),
       0xD7: ("setvibratorate", "b"), 0xD6: ("setupdatesperframe_unimplemented", "b"), 0xD4: ("setreverb", "b"), 0xD3: ("pitchbend", "s"), 0xD2: ("setsustain", "b"),
       0xD1: ("setnoteallocationpolicy", "b"), 0xD0: ("stereoheadseteffects", "b"), 0xCC: ("setval", "b"), 0xCB: ("readseq", "P"), 0xCA: ("setmutebhv", "b"),
       0xC9: ("bitand", "b"), 0xC8: ("subtract", "b"), 0xC7: ("writeseq", "bP"), 0xC6: ("setbank", "b"), 0xC5: ("dynsetdyntable", ""), 0xC4: ("largenoteson", ""),
       0xC3: ("largenotesoff", ""), 0xC2: ("setdyntable", "T"), 0xC1: ("setinstr", "b")}
_CHN = {0x00: ("testlayerfinished", ""), 0x10: ("startchannel", "C"), 0x20: ("disablechannel", ""), 0x30: ("iowriteval2", "b"), 0x40: ("ioreadval2", "b"),
        0x50: ("ioreadvalsub", ""), 0x60: ("setnotepriority", ""), 0x70: ("iowriteval", ""), 0x80: ("ioreadval", ""), 0x90: ("setlayer", "L"), 0xA0: ("freelayer", ""), 0xB0: ("dynsetlayer", "")}
_LY = {**_FLOW, 0xC0: ("delay", "v"), 0xC1: ("setshortnotevelocity", "b"), 0xC2: ("transpose", "s"), 0xC3: ("setshortnotedefaultplaypercentage", "v"),
       0xC4: ("somethingon", ""), 0xC5: ("somethingoff", ""), 0xC6: ("setinstr", "b"), 0xC7: ("portamento", "*"), 0xC8: ("disableportamento", ""),
       0xC9: ("setshortnoteduration", "b"), 0xCA: ("setpan", "b")}

class Ins:
    __slots__ = ("off", "kind", "op", "name", "args", "raw")
    def __repr__(s): return f"{s.off:04X}: {s.raw.hex():<14} {s.kind:5} {s.name} " + " ".join(f"{x:#x}" if abs(x) > 255 else str(x) for x in s.args)

def disasm(d, strict=True, hints=None):
    """Recursive-descent parse from offset 0. -> (dict offset->Ins, coverage bytearray, odd list, dyn tables, envelopes).
    largenoteson persists on the channel between startchannel calls, so the note encoding is taken from a trace (hints)."""
    if hints is None:
        try: hints = trace(d)["large"]
        except Exception: hints = {}
    ins = {}; cov = bytearray(len(d)); work = [("seq", 0, None)]; seen = set(); odd = []; envs = set(); tables = set()
    def one(kind, p, large):
        o = p; op = d[p]; p += 1; args = []
        if kind == "layer" and op < 0xC0:
            t = op & 0xC0
            if large: nm, f = {0: ("note0", "vbb"), 0x40: ("note1", "vb"), 0x80: ("note2", "bb")}[t]
            else: nm, f = {0: ("shortnote0", "v"), 0x40: ("shortnote1", ""), 0x80: ("shortnote2", "")}[t]
            args = [op & 63]
        elif kind == "layer":
            if op in _LY: nm, f = _LY[op]
            elif op >> 4 == 0xD: nm, f, args = "setshortnotevelocityfromtable", "", [op & 15]
            elif op >> 4 == 0xE: nm, f, args = "setshortnotedurationfromtable", "", [op & 15]
            else: raise ValueError(f"bad layer op {op:02X} at {o:04X}")
        else:
            hi, lo = (_SEQ, _SEQN) if kind == "seq" else (_CH, _CHN)
            if op in hi and (op >= 0xC0): nm, f = hi[op]
            elif op < 0xC0 and (op & 0xF0) in lo: nm, f = lo[op & 0xF0]; args = [op & 15]
            else: raise ValueError(f"bad {kind} op {op:02X} at {o:04X}")
        ptr = []
        def rv():
            nonlocal p
            v = d[p]; p += 1
            if v & 0x80: v = (v & 0x7F) << 8 | d[p]; p += 1
            return v
        for c in f:
            if c == "b": args.append(d[p]); p += 1
            elif c == "s": args.append(struct.unpack_from("b", d, p)[0]); p += 1
            elif c == "v": args.append(rv())
            elif c == "*":
                m = d[p]; args += [m, d[p + 1]]; p += 2
                if m & 0x80: args.append(d[p]); p += 1
                else: args.append(rv())
            else: v = d[p] << 8 | d[p + 1]; p += 2; args.append(v); ptr.append((c, v)) if c != "h" else None
        i = Ins(); i.off, i.kind, i.op, i.name, i.args, i.raw = o, kind, op, nm, args, bytes(d[o:p]); return i, p, ptr
    while work:
        kind, p, large = work.pop()
        if (kind, p) in seen: continue
        while (kind, p) not in seen:
            seen.add((kind, p))
            if p >= len(d): odd.append((p, "ran off the end")); break
            try: i, q, ptr = one(kind, p, large)
            except (ValueError, IndexError) as e:
                if strict: raise
                odd.append((p, str(e))); break
            if p in ins and ins[p].kind != kind: odd.append((p, f"shared by {ins[p].kind} and {kind}"))
            ins[p] = i
            for k in range(p, q): cov[k] = 1
            if i.name == "largenoteson": large = True
            if i.name == "largenotesoff": large = False
            for c, v in ptr:
                if c == "@": work.append((kind, v, large))
                elif c == "C": work.append(("chan", v, hints.get(v, large)))
                elif c == "L": work.append(("layer", v, hints.get(v, large)))
                elif c == "E": envs.add(v)
                elif c == "T": tables.add((v, large))
                elif c == "P": odd.append((p, f"data pointer {v:04X}"))
            p = q
            if i.name in ("jump",) or (i.name == "end"): break
    for e in envs:
        k = e
        while k + 4 <= len(d):
            dl = struct.unpack_from(">h", d, k)[0]
            for j in range(k, k + 4): cov[j] = 1
            k += 4
            if dl <= 0: break
    return ins, cov, odd, sorted(tables), sorted(envs)

def encode(i):
    """Ins -> bytes from its decoded fields only (used for the round-trip check). Prefers the canonical short form for var delays."""
    a = Asm(); A = i.args; ti = 0
    if i.kind == "layer" and i.op < 0xC0: a.u8(i.op & 0xC0 | A[0]); f = {"note0": "vbb", "note1": "vb", "note2": "bb", "shortnote0": "v"}.get(i.name, ""); ti = 1
    elif i.kind == "layer":
        a.u8(i.op); f = _LY[i.op][1] if i.op in _LY else ""
    else:
        hi, lo = (_SEQ, _SEQN) if i.kind == "seq" else (_CH, _CHN)
        if i.op >= 0xC0: a.u8(i.op); f = hi[i.op][1]
        else: a.u8(i.op & 0xF0 | A[0]); f = lo[i.op & 0xF0][1]; ti = 1
    for c in f:
        if c in "bs": a.u8(A[ti])
        elif c == "v": a.var(A[ti])
        elif c == "*": a.u8(A[0], A[1]); a.u8(A[2]) if A[0] & 0x80 else a.var(A[2]); break
        else: a.u16(A[ti])
        ti += 1
    return bytes(a.b)

# ------------------------------------------------------------------------------------------------ tracer (executes the script like the engine)

class _S:  # script state
    def __init__(s, pc): s.pc = pc; s.st = []; s.it = {}; s.delay = 0

def trace(d, max_ticks=48 * 4 * 200, variation=0, banklist=None):
    """Execute the sequence tick by tick. -> dict(notes=[(tick, ch, layer, midi or drum idx, ticks, vel, gate, inst, bank)], tempo=[(tick,bpm)],
    loop=(from_tick,to_tick) or None, end=tick, poly=max simultaneous gated notes)"""
    d = bytearray(d); notes = []; tempo = []; info = {"loop": None, "end": None, "large": {}}
    seq = _S(0); seq.val = -1; chans = {}; tpose = 0; seen = {}; svt = [12,25,38,51,57,64,71,76,83,89,96,102,109,115,121,127]; sdt = [229,203,177,151,139,126,113,100,87,74,61,48,36,23,10,0]
    def rd(s): v = d[s.pc]; s.pc += 1; return v
    def r16(s): v = d[s.pc] << 8 | d[s.pc + 1]; s.pc += 2; return v
    def rv(s):
        v = rd(s)
        return (v & 0x7F) << 8 | rd(s) if v & 0x80 else v
    s8 = lambda v: v - 256 if v > 127 else v
    def flow(s, op):
        """common flow ops; True if handled"""
        if op == 0xFC: t = r16(s); s.st.append(["c", s.pc]); s.pc = t
        elif op == 0xF8: n = rd(s) or 256; s.st.append(["l", s.pc, n])
        elif op == 0xF7:
            s.st[-1][2] -= 1
            if s.st[-1][2]: s.pc = s.st[-1][1]
            else: s.st.pop()
        elif op == 0xFB: s.pc = r16(s)
        else: return False
        return True
    for tick in range(max_ticks):
        # sequence script
        if seq.delay > 1: seq.delay -= 1
        else:
            guard = 0
            while True:
                guard += 1
                if guard > 10000: raise RuntimeError(f"sequence script spins at {seq.pc:04X}")
                at = seq.pc; op = rd(seq)
                if op == 0xFF:
                    if not seq.st: info["end"] = tick; break
                    seq.pc = seq.st.pop()[1]; continue
                if op == 0xFD: seq.delay = rv(seq); break
                if op == 0xFE: seq.delay = 1; break
                if op == 0xFB:
                    t = r16(seq)
                    if t < at and info["loop"] is None and t in seen: info["loop"] = (tick, seen[t])
                    seq.pc = t; seen.setdefault(t, tick); continue
                seen.setdefault(at, tick)
                if flow(seq, op): continue
                if op in (0xFA, 0xF9, 0xF5):
                    t = r16(seq)
                    if (op == 0xFA and seq.val == 0) or (op == 0xF9 and seq.val < 0) or (op == 0xF5 and seq.val >= 0): seq.pc = t
                elif op == 0xDD: tempo.append((tick, rd(seq)))
                elif op == 0xDC: tempo.append((tick, (tempo[-1][1] if tempo else 120) + s8(rd(seq))))
                elif op == 0xDF: tpose = s8(rd(seq))
                elif op == 0xDE: tpose += s8(rd(seq))
                elif op == 0xD2: p = r16(seq); svt = d[p:p + 16]
                elif op == 0xD1: p = r16(seq); sdt = d[p:p + 16]
                elif op == 0xD7 or op == 0xD6:
                    m = r16(seq)
                    for c in range(16):
                        if m >> c & 1:
                            chans.pop(c, None)
                            if op == 0xD7: chans[c] = C = _S(0); C.on = False; C.ly = {}; C.large = False; C.tr = 0; C.inst = None; C.bank = -1; C.val = 0; C.dyn = 0; C.fin = False
                elif op == 0xCC: seq.val = rd(seq)
                elif op == 0xC9: seq.val &= rd(seq)
                elif op == 0xC8: seq.val -= rd(seq)
                elif op in (0xDB, 0xDA, 0xD5, 0xD3, 0xD0, 0xF2): rd(seq)
                elif op in (0xF1, 0xD4): pass
                elif op & 0xF0 == 0x90 and op < 0xC0:
                    p = r16(seq); C = chans.get(op & 15)
                    if C: info["large"].setdefault(p, C.large); C.on = True; C.fin = False; C.pc = p; C.st = []; C.delay = 0; C.ly = {}
                elif op & 0xF0 == 0x80: seq.val = variation - 256 if variation > 127 else variation
                elif op & 0xF0 == 0x50: seq.val -= variation
                elif op & 0xF0 == 0x70: variation = seq.val
                elif op < 0x10: seq.val = int(op & 15 in chans and chans[op & 15].fin)
                else: raise ValueError(f"seq op {op:02X} at {at:04X}")
        if info["end"] is not None: break
        for c, C in list(chans.items()):
            if not C.on: continue
            if C.delay: C.delay -= 1
            guard = 0
            while C.delay == 0:
                guard += 1
                if guard > 10000: raise RuntimeError(f"channel {c} script spins at {C.pc:04X}")
                at = C.pc; op = rd(C)
                if op == 0xFF:
                    if not C.st: C.on = False; C.fin = True; C.ly = {}; break
                    C.pc = C.st.pop()[1]; continue
                if op == 0xFE: break
                if op == 0xFD: C.delay = rv(C); break
                if op == 0xF3: C.delay = 1 << 30; break
                if flow(C, op): continue
                if op == 0xF6: C.st.pop()
                elif op in (0xFA, 0xF9, 0xF5):
                    t = r16(C)
                    if (op == 0xFA and C.val == 0) or (op == 0xF9 and C.val < 0) or (op == 0xF5 and C.val >= 0): C.pc = t
                elif op == 0xC4: C.large = True
                elif op == 0xC3: C.large = False
                elif op == 0xC1: C.inst = rd(C)
                elif op == 0xC6: C.bank = rd(C)
                elif op == 0xDB: C.tr = s8(rd(C))
                elif op == 0xCC: C.val = s8(rd(C))
                elif op == 0xC9: C.val &= rd(C)
                elif op == 0xC8: C.val -= s8(rd(C))
                elif op == 0xCB: C.val = s8(d[(r16(C) + C.val) & 0xFFFF])
                elif op == 0xC7: a = rd(C); p = r16(C); d[p] = (C.val + a) & 255
                elif op == 0xC2: C.dyn = r16(C)
                elif op == 0xC5: p = C.dyn + 2 * C.val; C.dyn = d[p] << 8 | d[p + 1]
                elif op == 0xE4:
                    if C.val != -1: p = C.dyn + 2 * C.val; C.st.append(["c", C.pc]); C.pc = d[p] << 8 | d[p + 1]
                elif op >= 0xC0 and op in _CH:
                    for f in _CH[op][1]: r16(C) if f in "hEPT" else rd(C)
                elif op & 0xF0 == 0x90: l = _S(r16(C)); info["large"][l.pc] = C.large; l.tr = 0; l.gate = 0x80; l.vel = 0; l.last = 0; l.defd = 0; l.inst = None; C.ly[op & 15] = l
                elif op & 0xF0 == 0xB0:
                    p = C.dyn + 2 * C.val; l = _S(d[p] << 8 | d[p + 1]); l.tr = 0; l.gate = 0x80; l.vel = 0; l.last = 0; l.defd = 0; l.inst = None; C.ly[op & 15] = l
                elif op & 0xF0 == 0xA0: C.ly.pop(op & 15, None)
                elif op & 0xF0 == 0x10:
                    p = r16(C); D = chans.get(op & 15)
                    if D: D.on = True; D.pc = p; D.st = []; D.delay = 0; D.ly = {}
                elif op & 0xF0 == 0x00: C.val = 0 if op & 15 in C.ly else 1
                elif op & 0xF0 in (0x30, 0x40): rd(C)
                elif op & 0xF0 == 0x80: C.val = -1
                elif op & 0xF0 in (0x20, 0x50, 0x60, 0x70): pass
                else: raise ValueError(f"chan op {op:02X} at {at:04X}")
            for li, l in list(C.ly.items()):
                if l.delay > 1: l.delay -= 1; continue
                guard = 0
                while True:
                    guard += 1
                    if guard > 10000: raise RuntimeError(f"layer script spins at {l.pc:04X}")
                    at = l.pc; op = rd(l)
                    if op == 0xFF:
                        if not l.st: del C.ly[li]; break
                        l.pc = l.st.pop()[1]; continue
                    if op == 0xC0: l.delay = rv(l); break
                    if op < 0xC0:
                        t = op & 0xC0
                        if C.large:
                            dd = rv(l) if t != 0x80 else l.last; l.vel = rd(l); l.gate = rd(l) if t != 0x40 else 0; l.last = dd
                        else:
                            dd = rv(l) if t == 0 else l.defd if t == 0x40 else l.last
                            if t == 0: l.last = dd
                        l.delay = dd; drum = C.inst == 0x7F
                        p = (op & 63) + C.tr + l.tr + (0 if drum else tpose + SEMI0)
                        notes.append((tick, c, li, p, dd, l.vel, 1 - l.gate / 256, "drum" if drum else l.inst if l.inst is not None else C.inst, C.bank)); break
                    if flow(l, op): continue
                    if op == 0xC1: l.vel = rd(l)
                    elif op == 0xC2: l.tr = s8(rd(l))
                    elif op == 0xC9: l.gate = rd(l)
                    elif op == 0xC3: l.defd = rv(l)
                    elif op == 0xC6: l.inst = rd(l)
                    elif op == 0xCA: rd(l)
                    elif op == 0xC7:
                        m = rd(l); rd(l); rd(l) if m & 0x80 else rv(l)
                    elif op in (0xC4, 0xC5, 0xC8): pass
                    elif op >> 4 == 0xD: l.vel = svt[op & 15]
                    elif op >> 4 == 0xE: l.gate = sdt[op & 15]
                    else: raise ValueError(f"layer op {op:02X} at {at:04X}")
        if info["loop"] and tick >= info["loop"][0]: break
    ev = []
    for n in notes: ev += [(n[0], 1), (n[0] + max(1, int(n[4] * n[6])), -1)]
    k = m = 0
    for _, x in sorted(ev): k += x; m = max(m, k)
    info.update(notes=notes, tempo=tempo, poly=m); return info

def verify(d, nm="", quiet=False):
    ins, cov, odd, tables, envs = disasm(d, strict=False)
    bad = [i for i in ins.values() if encode(i) != i.raw]
    longv = [i for i in bad if len(encode(i)) < len(i.raw)]
    T = trace(d); L = T["loop"]; bpm = T["tempo"][0][1] if T["tempo"] else 120
    r = dict(name=nm, size=len(d), ins=len(ins), coverage=sum(cov) / len(d), reencode_diff=len(bad), of_which_noncanonical_long_delays=len(longv), notes=len(T["notes"]),
             channels=sorted({n[1] for n in T["notes"]}), poly=T["poly"], bpm=bpm, loop=L, end=T["end"], odd=odd[:6], tables=tables)
    if L: r["loop_beats"] = (L[0] - L[1]) / TPB; r["intro_beats"] = L[1] / TPB; r["loop_seconds"] = r["loop_beats"] / bpm * 60
    if not quiet: print(r)
    return r

# ------------------------------------------------------------------------------------------------ renderer (real engine)

class Engine:
    _lib = None
    def __init__(s):
        if Engine._lib is None:
            p = HERE + "/render/libm64eng.dylib"
            if not os.path.exists(p): os.system(HERE + "/render/build.sh")
            L = Engine._lib = ctypes.CDLL(p); L.eng_sample.restype = ctypes.c_void_p; L.eng_init(); Engine._s = {}; Engine._b = set()
            L.eng_chanscale.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_float]
            L.eng_inst.argtypes = [ctypes.c_int] * 5 + [ctypes.c_void_p, ctypes.c_int] + [ctypes.c_void_p, ctypes.c_float] * 3
            L.eng_drum.argtypes = [ctypes.c_int] * 4 + [ctypes.c_void_p, ctypes.c_int, ctypes.c_void_p, ctypes.c_float]
        s.L = Engine._lib
    def sample(s, path):
        if path not in Engine._s:
            x = load_sample(path); S = lambda v: (ctypes.c_int16 * max(1, len(v)))(*v)
            Engine._s[path] = s.L.eng_sample(x.data, len(x.data), x.start, x.end, x.count, S(x.state), len(x.state), x.order, x.npred, S(x.book), len(x.book))
        return Engine._s[path]
    def bank(s, b):
        if b in Engine._b: return
        Engine._b.add(b); B = banks()[b]; s.L.eng_bank(b, len(B.insts), len(B.drums))
        E = lambda e: (ctypes.c_int16 * (2 * len(e)))(*[v for p in e for v in p])
        z = lambda x: (s.sample(x.sample), x.tuning) if x else (None, 0.0)
        for i, n in enumerate(B.insts):
            if n: s.L.eng_inst(b, i, n.rlo, n.rhi, n.release, E(n.env), len(n.env), *z(n.lo), *z(n.med), *z(n.hi))
        for i, n in enumerate(B.drums): s.L.eng_drum(b, i, n.release, n.pan, E(n.env), len(n.env), s.sample(n.sample), n.tuning)

def render(data, bank_list, out=None, seconds=30.0, vol=75, preset=0, notes=0, variation=0, solo=None, mute=(), pause_at=None, reset=True):
    """Render to s16 stereo 32 kHz. vol = sBackgroundMusicDefaultVolume entry. preset = SET_BACKGROUND_MUSIC settingsPreset (reverb).
    solo/mute = channel numbers. -> numpy array (n,2); info on Engine.last (max/avg voices, dropped-voice buffers)."""
    import numpy as np
    e = Engine(); bank_list = [bank_id(b) for b in bank_list]
    for b in bank_list: e.bank(b)
    e.L.eng_seq(0x7E, bytes(data), len(data), bytes(bank_list), len(bank_list))
    if not e.L.eng_reset(preset, notes): raise RuntimeError("audio heap too small for this preset")
    e.L.eng_play(0, 0x7E, vol, variation); buf = (ctypes.c_int16 * (544 * 2))(); outb = []; n = 0; k = 0; v = []; dr = 0
    while n < seconds * 32000 and e.L.eng_enabled(0):
        c = 544 if k % 3 == 2 else 528; k += 1
        if solo is not None or mute:
            for ch in range(16): e.L.eng_chanscale(0, ch, 0.0 if (solo is not None and ch != solo and ch not in (solo if isinstance(solo, (list, tuple)) else ())) or ch in mute else 1.0)
        if pause_at: e.L.eng_mute(0, int(pause_at[0] <= n / 32000 < pause_at[1]))
        v.append(e.L.eng_buffer(buf, c)); dr += e.L.eng_dropped(0) > 0; outb.append(np.frombuffer(buf, dtype=np.int16, count=c * 2).copy()); n += c
    a = np.concatenate(outb).reshape(-1, 2) if outb else np.zeros((0, 2), np.int16)
    Engine.last = dict(max_voices=max(v or [0]), avg_voices=sum(v) / max(1, len(v)), dropped_buffers=dr, buffers=len(v), seconds=n / 32000, ended=not e.L.eng_enabled(0))
    if out: write_wav(out, a)
    return a

def write_wav(path, a, rate=32000):
    with wave.open(path, "wb") as w: w.setnchannels(a.shape[1]); w.setsampwidth(2); w.setframerate(rate); w.writeframes(a.astype("<i2").tobytes())
def read_wav(path):
    import numpy as np
    with wave.open(path) as w: return np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, w.getnchannels()), w.getframerate()

def stats(a, rate=32000):
    """peak dBFS, RMS dBFS, clipped sample count, L/R balance dB, per-band energy split"""
    import numpy as np
    x = a.astype(float) / 32768; db = lambda v: round(float(20 * np.log10(max(v, 1e-9))), 1); m = x.mean(1); n = len(m)
    F = np.abs(np.fft.rfft(m * np.hanning(n))) ** 2; f = np.fft.rfftfreq(n, 1 / rate); tot = F.sum() + 1e-20
    bands = {k: round(float(F[(f >= lo) & (f < hi)].sum() / tot), 3) for k, lo, hi in (("<120", 0, 120), ("120-500", 120, 500), ("500-2k", 500, 2000), ("2k-6k", 2000, 6000), (">6k", 6000, 1e9))}
    w = rate // 2; r = [float(np.sqrt((m[i:i + w] ** 2).mean())) for i in range(0, n - w, w)]
    return dict(seconds=round(n / rate, 2), peak_db=db(np.abs(x).max()), rms_db=db(np.sqrt((x ** 2).mean())), clipped=int((np.abs(a.astype(int)) >= 32767).sum()),
                lr_db=round(db(np.sqrt((x[:, 0] ** 2).mean())) - db(np.sqrt((x[:, 1] ** 2).mean())), 1), quietest_half_second_db=db(min(r or [0])), loudest_half_second_db=db(max(r or [0])), bands=bands)

def export(song, track):
    """Writes a finished score to src/audio/custom/<track>.inc.c, where src/audio/custom_sequences.c picks it up."""
    d = song.build(); v = verify(d, track, quiet=True)
    if v["odd"] or v["reencode_diff"] or v["coverage"] < .99: raise ValueError(f"{track}: the sequence doesn't parse cleanly: {v}")
    out = f"{REPO}/src/audio/custom/{track}.inc.c"
    with open(out, "w") as f: f.write(f"// Generated by expansion/music/{track}.py: change the score there, not here.\n" + song.to_c("gSeq" + track.capitalize()))
    print(f"{out}: {len(d)} bytes, intro {v['intro_beats']:g} beats, loop {v['loop_beats']:g} beats")

# ------------------------------------------------------------------------------------------------ CLI

def _get(x):
    if os.path.exists(x): return None, None, open(x, "rb").read()
    return load_seq(x)

def _short(p): return p.split("sound/samples/")[-1]

def main(av):
    if not av: print(__doc__); return
    c, av = av[0], av[1:]; opt = {}; pos = []
    i = 0
    while i < len(av):
        if av[i].startswith("--"):
            if av[i] == "--full": opt["full"] = True; i += 1
            else: opt[av[i][2:]] = av[i + 1]; i += 2
        else: pos.append(av[i]); i += 1
    if c == "banks":
        for b in sorted(banks().values(), key=lambda b: b.id):
            print(f"\nbank {b.id:02X} ({b.name})")
            for k, n in enumerate(b.insts):
                if n is None: print(f"  inst {k:2}: -"); continue
                z = [f"<{name(n.rlo+SEMI0)}: {_short(n.lo.sample)} x{n.lo.tuning:.4f}"] if n.lo else []
                z += [f"{_short(n.med.sample)} x{n.med.tuning:.4f}"] if n.med else []
                z += [f">{name(n.rhi+SEMI0)}: {_short(n.hi.sample)} x{n.hi.tuning:.4f}"] if n.hi else []
                print(f"  inst {k:2}: {' | '.join(z)}  rel={n.release}" + (f" env={n.env}" if "full" in opt else ""))
            for k, n in enumerate(b.drums): print(f"  drum {k:2}: {_short(n.sample)} x{n.tuning:.4f} pan={n.pan} rel={n.release}" + (f" env={n.env}" if "full" in opt else ""))
    elif c == "seqs":
        for n in seq_names(): i, bs, d = load_seq(n); print(f"{i:02X} {n:28} banks={[f'{b:02X}' for b in bs]} {len(d)} bytes")
    elif c == "extract": open(pos[1], "wb").write(load_seq(pos[0])[2])
    elif c == "disasm":
        ins, cov, odd, tables, envs = disasm(_get(pos[0])[2], strict=False)
        for o in sorted(ins): print(ins[o])
        print("coverage", sum(cov) / len(cov), "odd", odd, "dyn tables", tables, "envelopes", envs)
    elif c == "verify":
        for p in pos: verify(_get(p)[2], p)
    elif c == "trace":
        T = trace(_get(pos[0])[2])
        for t, ch, l, p, d, v, g, inst, b in T["notes"]: print(f"{t/TPB:9.3f} ch{ch:<2} L{l} {('drum%d' % p) if inst == 'drum' else name(p):7} {d/TPB:7.3f} v{v:<3} g{g:.2f} i{inst} b{b}")
        print({k: v for k, v in T.items() if k != "notes"})
    elif c == "render":
        i, bs, d = _get(pos[0]); bs = opt["banks"].split(",") if "banks" in opt else bs
        a = render(d, bs, pos[1], float(opt.get("seconds", 30)), int(opt.get("vol", 75)), int(opt.get("preset", 0)), solo=int(opt["solo"]) if "solo" in opt else None, variation=int(opt.get("variation", 0)))
        print(Engine.last, stats(a))
    elif c == "stats": a, r = read_wav(pos[0]); print(stats(a, r))
    else: print(__doc__)

if __name__ == "__main__": main(sys.argv[1:])
