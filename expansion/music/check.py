#!/usr/bin/env python3
"""Measures a track of the Forgotten Wing without anybody listening to it.

  python3 expansion/music/check.py [tbt wmh ...]        pass/fail list for each track (all five without a name)
  python3 expansion/music/check.py tbt --levels         loudness per section and instrument
  python3 expansion/music/check.py tbt --harmony        chord per half bar, and every note that rubs against it
  python3 expansion/music/check.py tbt --clashes        every semitone and minor ninth, with its place
  python3 expansion/music/check.py tbt --score [A B]    the notes, bar by bar
  python3 expansion/music/check.py tbt --roll DIR       piano rolls, one picture per section
  python3 expansion/music/check.py tbt --wav DIR        intro + loop + 10 seconds
  python3 expansion/music/check.py --original           the same loudness numbers for tracks of the original game

Loudness is LUFS (ITU BS.1770, gated), which follows the ear better than RMS; both are measured with the game's own audio engine.
"""
import importlib, os, sys
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import m64lib
from m64lib import TPB, Engine, load_seq, name, render, stats, trace, verify

TRACKS = ["tbt", "wmh", "sss", "mnc", "slo"]
ORIGINAL = {"level_grass": 75, "level_slide": 65, "level_snow": 70, "level_water": 75, "level_hot": 75, "level_underground": 85, "level_spooky": 80, "level_inside_castle": 70,
            "level_koopa_road": 70}
RATE = 32000
REAL = 1.0028           # the engine runs this much faster than the tempo says


# ------------------------------------------------------------------------------------------------ the score as a flat list

class Score:
    def __init__(s, song):
        s.song = song; s.notes = []; s.secs = []; t = 0; s.tempo = [(0, song.tempo)]
        for nm in song.order:
            sec = song.sec[nm]; s.secs.append((nm, t, sec.len))
            for at, bpm in sorted(sec.tempo): s.tempo.append((t + at, bpm))
            for tr in sec.tr.values():
                for li, v in enumerate(tr.v):
                    for st, d, p, vel, gate, slide in v.ev: s.notes.append((t + st, d, p, vel, gate, tr.inst, nm, li))
            t += sec.len
        s.len = t; s.notes.sort(key=lambda n: (n[0], n[2])); s.loop = s.secs[song.loop][1] if song.loop is not None else None
        s.beats = song.beats
    def sec(s, tick):
        """seconds from the start to a tick"""
        x = 0; ev = s.tempo + [(1 << 40, 0)]
        for (a, bpm), (b, _) in zip(ev, ev[1:]):
            if tick <= a: break
            x += (min(tick, b) - a) / TPB * 60 / bpm
        return x / REAL
    def pitched(s): return [n for n in s.notes if not n[5].drums and not unpitched(n[5])]

def unpitched(i):
    z = getattr(i, "zones", None); m = (z.med or z.lo or z.hi).sample if z else ""
    return any(k in m for k in ("hihat", "cymbal", "snare", "triangle", "kick", "rimshot", "sleigh", "cabasa"))


# ------------------------------------------------------------------------------------------------ loudness

def k_weight(a):
    """BS.1770 filter in the frequency domain, stereo float in and out"""
    x = a.astype(float) / 32768; n = len(x); f = np.fft.rfftfreq(n, 1 / RATE); w = 1j * 2 * np.pi * np.maximum(f, 1e-3)
    def biquad(f0, q, vh, vb, vl): w0 = 2 * np.pi * f0; return (vh * w ** 2 + vb * w * w0 / q + vl * w0 ** 2) / (w ** 2 + w * w0 / q + w0 ** 2)
    g = 10 ** (3.99984 / 20); H = biquad(1681.97, .7071752, g, g ** .4996667741, 1) * biquad(38.135, .50032703, 1, 0, 0)
    return np.stack([np.fft.irfft(np.fft.rfft(x[:, c]) * H, n) for c in range(2)], 1)

def lufs(k, gated=True):
    """integrated loudness of k-weighted samples; 400 ms blocks"""
    b = int(.4 * RATE); h = b // 4; p = (k ** 2).sum(1); c = np.concatenate([[0], np.cumsum(p)])
    if len(k) <= b: return -.691 + 10 * np.log10(max(p.mean() if len(p) else 0, 1e-12))
    m = np.array([(c[i + b] - c[i]) / b for i in range(0, len(k) - b, h)])
    if gated:
        m = m[m > 10 ** ((-70 + .691) / 10)]
        if not len(m): return -99.0
        m = m[m > m.mean() * .1]
    return float(-.691 + 10 * np.log10(max(m.mean(), 1e-12)))

def play(song, seconds, **kw): return song.render(seconds=seconds, **kw)


# ------------------------------------------------------------------------------------------------ harmony

CHORDS = {"": (0, 4, 7), "m": (0, 3, 7), "7": (0, 4, 7, 10), "m7": (0, 3, 7, 10), "maj7": (0, 4, 7, 11), "6": (0, 4, 7, 9), "m6": (0, 3, 7, 9), "dim": (0, 3, 6), "dim7": (0, 3, 6, 9), "m7b5": (0, 3, 6, 10),
          "sus4": (0, 5, 7), "sus2": (0, 2, 7), "7sus4": (0, 5, 7, 10), "aug": (0, 4, 8), "9": (0, 2, 4, 7, 10), "maj9": (0, 2, 4, 7, 11), "m9": (0, 2, 3, 7, 10), "7b9": (0, 1, 4, 7, 10), "add9": (0, 2, 4, 7), "5": (0, 7),
          "m11": (0, 2, 3, 5, 7, 10), "maj9#11": (0, 2, 4, 6, 7, 11), "13": (0, 2, 4, 7, 9, 10), "9sus4": (0, 2, 5, 7, 10)}

def guess(weights, bass):
    """best chord name for {pitch class: weight}"""
    tot = sum(weights.values()); best = None
    for r in range(12):
        for q, t in CHORDS.items():
            pcs = {(r + x) % 12 for x in t}; inside = sum(w for p, w in weights.items() if p in pcs)
            missing = sum(1 for x in t[:3] if (r + x) % 12 not in weights and x != 7)
            sc = inside / tot - .17 * missing - .035 * len(t) + (.10 if r == bass else 0) + (.02 if bass in pcs else -.1)
            if best is None or sc > best[0]: best = (sc, r, q, pcs)
    _, r, q, pcs = best; nm = name(60 + r)[:-1] + q
    return nm + ("/" + name(60 + bass)[:-1] if bass != r else ""), pcs

def harmony(sc, only=(), quiet=False):
    """-> list of (section, bar, beat, seconds, what) of notes that rub: long or accented, outside the chord, and not left by step"""
    P = sc.pitched(); out = []; bar = int(sc.beats * TPB); unit = bar // 2 if sc.beats % 2 == 0 else bar
    lines = {}
    for n in P: lines.setdefault((n[5].name, n[7]), []).append(n)
    after = {}
    for ln in lines.values():
        for a, b in zip(ln, ln[1:]): after[a] = b
    for nm, t0, L in sc.secs:
        if only and nm not in only: continue
        row = []
        for k in range(0, L, unit):
            a, b = t0 + k, t0 + min(k + unit, L); on = [n for n in P if n[0] < b and n[0] + n[1] * n[4] > a + 2]
            if not on: row.append("-"); continue
            w = {}
            for t, d, p, v, g, i, _, _ in on: ov = min(b, t + d * g) - max(a, t); w[p % 12] = w.get(p % 12, 0) + ov * (v / 100) * (1.6 if t <= a + 4 else 1)
            bn = min((n for n in on if n[0] <= a + TPB), key=lambda n: n[2], default=min(on, key=lambda n: n[2])); c, pcs = guess(w, bn[2] % 12); row.append(c)
            for n in on:
                t, d, p, v, g, i, _, _ = n
                if p % 12 in pcs or t < a and t + d * g < a + TPB / 2: continue
                q = after.get(n); step = q and abs(q[2] - p) <= 2 and q[0] - (t + d) <= TPB // 2; strong = (max(t, a) - t0) % TPB <= 4; ln = min(d * g, b - t)
                if (ln >= TPB * .9 or strong and ln > TPB * .3) and not step: out.append((nm, k // bar + 1, k % bar / TPB + 1, f"{i.name} {name(p)} at beat {(t - t0) % bar / TPB + 1:.2f} for {d / TPB:.2f} over {c}"))
        if not quiet:
            print(f"  {nm}"); per = bar // unit
            for q in range(0, len(row), per * 4): print("   ", " | ".join(" ".join(f"{x:9}" for x in row[j:j + per]) for j in range(q, min(q + per * 4, len(row)), per)))
    return out

def clashes(sc, step=TPB // 2):
    """moments where a semitone, major seventh below a tone apart in register, or minor ninth sounds between two held notes -> [(section, bar, beat, a, b, struck together)]"""
    P = sc.pitched(); out = []; tot = 0; bar = int(sc.beats * TPB)
    for nm, t0, L in sc.secs:
        for k in range(0, L, step):
            t = t0 + k + 3; tot += 1; on = [n for n in P if n[0] <= t < n[0] + n[1] * n[4]]
            for i, a in enumerate(on):
                for b in on[i + 1:]:
                    x = abs(a[2] - b[2])
                    if x in (1, 13): out.append((nm, k // bar + 1, k % bar / TPB + 1, f"{a[5].name} {name(a[2])}", f"{b[5].name} {name(b[2])}", a[0] >= t - 6 and b[0] >= t - 6))
    return out, tot


# ------------------------------------------------------------------------------------------------ print and draw

def score(sc, only=()):
    bar = int(sc.beats * TPB)
    for nm, t0, L in sc.secs:
        if only and nm not in only: continue
        for b in range(0, L, bar):
            print(f"-- {nm} bar {b // bar + 1}"); rows = {}
            for t, d, p, v, g, i, _, li in sc.notes:
                if t0 + b <= t < min(t0 + b + bar, t0 + L):
                    key = {x: k for k, x in i.drums.items()}.get(p, p) if i.drums else name(p)
                    rows.setdefault(i.name, []).append((t, f"{(t - t0 - b) / TPB + 1:.4g}:{key}" + ("" if i.drums or unpitched(i) else f"({d * g / TPB:.2g})")))
            for k, r in rows.items():
                g = {}
                for t, x in r: g.setdefault(t, []).append(x)
                print(f"   {k:6}", " ".join("+".join([x[0]] + [y.split(':')[1] for y in x[1:]]) for x in g.values()))

COLORS = [(214, 39, 40), (31, 119, 180), (44, 160, 44), (255, 127, 14), (148, 103, 189), (140, 86, 75), (227, 119, 194), (90, 90, 90), (188, 160, 0), (23, 170, 190), (0, 90, 60), (120, 0, 60)]

def roll(sc, folder, prefix):
    from PIL import Image, ImageDraw
    os.makedirs(folder, exist_ok=True); bar = int(sc.beats * TPB); P = sc.pitched(); names = list(dict.fromkeys(n[5].name for n in P)); col = {n: COLORS[k % 12] for k, n in enumerate(names)}
    drums = list(dict.fromkeys(n[5].name for n in sc.notes if n[5].name not in names))
    for nm, t0, L in sc.secs:
        N = [n for n in sc.notes if t0 <= n[0] < t0 + L]; Q = [n for n in N if n[5].name in names]
        if not Q: continue
        lo, hi = min(n[2] for n in Q) - 1, max(n[2] for n in Q) + 2; per = 4 if sc.beats == 4 else 6; W = 1500; ppt = (W - 60) / (per * bar); H = 7; rows = -(-L // (per * bar)); hh = (hi - lo) * H + 34 + 9 * len(drums)
        im = Image.new("RGB", (W, hh * rows + 16), "white"); D = ImageDraw.Draw(im); x = 50
        for n in dict.fromkeys(n[5].name for n in Q): D.rectangle([x, 3, x + 10, 12], fill=col[n]); D.text((x + 14, 1), n, fill="black"); x += 30 + 7 * len(n)
        for r in range(rows):
            y0 = 16 + r * hh + 14; Y = lambda p: y0 + (hi - 1 - p) * H
            for p in range(lo, hi):
                if p % 12 in (1, 3, 6, 8, 10): D.rectangle([50, Y(p), W - 10, Y(p) + H - 1], fill=(241, 241, 245))
                if p % 12 in (0, 7): D.text((14, Y(p) - 3), name(p), fill="black" if p % 12 == 0 else "grey")
            for b in range(int(per * sc.beats) + 1):
                X = 50 + b * TPB * ppt; D.line([X, y0, X, y0 + hh - 30], fill=(100, 100, 100) if b % sc.beats == 0 else (222, 222, 222))
                if b % sc.beats == 0 and b < per * sc.beats: D.text((X + 3, y0 - 12), f"{nm} {r * per + int(b // sc.beats) + 1}", fill="black")
            for k, d in enumerate(drums): D.text((2, y0 + (hi - lo) * H + 2 + k * 9), d, fill="black")
            for t, d, p, v, g, i, _, _ in N:
                q = t - t0 - r * per * bar
                if not 0 <= q < per * bar: continue
                X = 50 + q * ppt
                if i.name in names:
                    c = tuple(int(255 - (255 - z) * (.35 + .65 * v / 127)) for z in col[i.name]); D.rectangle([X, Y(p), X + max(2, d * g * ppt - 1), Y(p) + H - 1], fill=c, outline=tuple(z * 2 // 3 for z in c))
                else: y = y0 + (hi - lo) * H + 2 + drums.index(i.name) * 9; D.rectangle([X, y + 9 - v / 15, X + 3, y + 9], fill=(60, 60, 60))
        im.save(f"{folder}/{prefix}-{nm}.png")


# ------------------------------------------------------------------------------------------------ the checks

def load(track): return importlib.import_module(track).s

def check(track, opt):
    song = load(track); sc = Score(song); data = song.build(); V = verify(data, track, quiet=True); ok = True
    def line(good, what):
        nonlocal ok
        ok &= bool(good); print(f"  {'ok  ' if good else 'BAD '} {what}")
    end = sc.sec(sc.len); lp = sc.sec(sc.loop); total = 2 * end - lp
    a = play(song, total + 1); E = dict(Engine.last); k = k_weight(a); st = stats(a[:int(end * RATE)]); I = lufs(k[:int(end * RATE)])
    print(f"{track}: {len(data)} bytes, intro {lp:.1f} s, loop {end - lp:.1f} s, banks {' '.join('%02X' % b for b in song.banks)}")
    line(V["coverage"] > .99 and not V["odd"] and not V["reencode_diff"], f"file parses and survives a round trip (coverage {V['coverage']:.4f})")
    inc = f"{m64lib.REPO}/src/audio/custom/{track}.inc.c"; line(os.path.exists(inc) and song.to_c("gSeq" + track.capitalize()) in open(inc).read(), "src/audio/custom holds this version")
    ext = open(m64lib.REPO + "/src/audio/external.c").read(); m = [l for l in ext.split("\n") if f"// SEQ_LEVEL_{track.upper()}" in l]; line(m and int(m[0].split(",")[0]) == song.volume, f"volume {song.volume} matches external.c")
    line(-19.5 <= I <= -16.5, f"loudness {I:.1f} LUFS (wanted -18 +- 1.5; rms {st['rms_db']} dB)"); line(st["peak_db"] < -.5 and not st["clipped"], f"peak {st['peak_db']} dB, {st['clipped']} samples clipped"); line(abs(st["lr_db"]) < 2, f"left/right {st['lr_db']} dB")
    line(not E["dropped_buffers"], f"no notes dropped"); line(E["avg_voices"] <= 9, f"voices {E['avg_voices']:.1f} on average, {E['max_voices']} at most (the engine has 16)")
    s0, s1, s2 = (int(x * RATE) for x in (lp, end, total)); one, two = k[s0:s1], k[s1:s2]; w = RATE; d = [abs(lufs(one[i:i + w], False) - lufs(two[i:i + w], False)) for i in range(2 * w, min(len(one), len(two)) - w, w)]
    line(max(d) < 2.5, f"second time round differs by at most {max(d):.1f} dB in any second"); q = RATE // 2
    line(True, f"seam: last half second {lufs(k[s1 - q:s1], False):.1f}, first {lufs(k[s1:s1 + q], False):.1f} LUFS")
    step = np.abs(np.diff(a[s1 - RATE // 20:s1 + RATE // 20].astype(float), axis=0)).max(); usual = np.abs(np.diff(a[s0:s1].astype(float), axis=0)).max(); line(step <= usual, "no click at the seam")
    c, tot = clashes(sc); hard = [x for x in c if x[5]]; line(len({x[:3] for x in hard}) <= .02 * tot, f"semitones or minor ninths struck together at {len({x[:3] for x in hard})} of {tot} eighths, sounding at {len({x[:3] for x in c})}")
    if "--levels" in opt:
        print("  LUFS         " + "".join(f"{nm:>8}" for nm, _, _ in sc.secs)); T = [(int(sc.sec(t) * RATE), int(sc.sec(t + L) * RATE)) for _, t, L in sc.secs]
        print("  all          " + "".join(f"{lufs(k[x:y]):8.1f}" for x, y in T)); chans = {}
        for i in song.inst.values(): chans.setdefault(i.ch, []).append(i.name)
        for ch, nms in chans.items():
            b = k_weight(play(song, end, solo=ch)); used = [any(n[6] == nm and n[5].ch == ch for n in sc.notes) for nm, _, _ in sc.secs]
            print(f"  {'/'.join(nms):12} " + "".join(f"{lufs(b[x:y]):8.1f}" if u else "       ." for (x, y), u in zip(T, used)))
        vo = []
        for nm, t, L in sc.secs: vo.append(sum(n[1] * n[4] for n in sc.notes if t <= n[0] < t + L) / L)
        print("  written notes" + "".join(f"{v:8.1f}" for v in vo))
    if "--clashes" in opt:
        for x in c: print("   ", *x)
    return ok

def original():
    for nm, vol in ORIGINAL.items():
        i, banks, d = load_seq(nm); a = render(d, banks, seconds=90, vol=vol); st = stats(a); print(f"{nm:22} {lufs(k_weight(a)):6.1f} LUFS  rms {st['rms_db']}  peak {st['peak_db']}  voices {Engine.last['avg_voices']:.1f}/{Engine.last['max_voices']}")

if __name__ == "__main__":
    av = sys.argv[1:]; tracks = [x for x in av if x in TRACKS] or TRACKS; opt = [x for x in av if x.startswith("--")]; rest = [x for x in av if x not in tracks and not x.startswith("--")]; bad = 0
    if "--original" in opt: original(); sys.exit()
    for t in tracks:
        sc = Score(load(t))
        if "--score" in opt: score(sc, rest)
        elif "--harmony" in opt:
            print(t)
            for x in harmony(sc, rest): print("   ", *x)
        elif "--roll" in opt: roll(sc, rest[0], t)
        elif "--wav" in opt: os.makedirs(rest[0], exist_ok=True); load(t).render(f"{rest[0]}/{t}.wav", seconds=sc.sec(sc.len) + 10)
        else: bad += not check(t, opt)
    sys.exit(bool(bad))
