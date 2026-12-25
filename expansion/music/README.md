# The music of the Forgotten Wing

Each course has a track of its own, written as a Python score and played by the game's sound engine on the game's instruments. The scores
only name banks and instrument numbers, so nothing of the original's sounds or music is in this folder or in the generated files.

| Score | Course | The piece |
|---|---|---|
| `tbt.py` | Toybox Tumble | March of the toys in D for music box, glockenspiel and toy drums; then the same tune as a lullaby, until the spring runs down |
| `wmh.py` | Windmill Hollow | Folk waltz in G for ocarina, accordion and guitar, with a lift-off in B flat in the middle |
| `sss.py` | Sweet, Sweet Summit | Cakewalk in F, swung; the climb rises a step per bar, the summit has the tune in the horns at half speed |
| `mnc.py` | Midnight Carnival | Crooked fairground waltz in D minor for organ and harpsichord; it runs away, the power fails, midnight |
| `slo.py` | Starlight Orrery | Slow and floating; keys a major third apart, three "planets" circling every 3, 4 and 5 eighths |

The form, the keys and the motif are described at the top of each score.

```sh
python3 expansion/music/tbt.py                 # score -> src/audio/custom/tbt.inc.c
python3 expansion/music/check.py tbt           # measure it, without a game
tools/harness/build.sh                         # RECONFIGURE=1 when the .inc.c is new
```

## Tools

- `m64lib.py`: writes, reads and renders sequences. `m64lib.py banks` lists every instrument, `seqs` the original's tracks, `disasm` and
  `trace` show how one of them is made.
- `check.py`: loudness, peaks, voices, dropped notes, loop seam, clashes. Also prints the notes (`--score`), the chords (`--harmony`) and
  draws piano rolls (`--roll DIR`); `--wav DIR` writes something to listen to. Everything it reports should say `ok`.
- `render/build.sh`: builds the game's own audio engine as a library, which both use. Needs numpy, a configured `build-cmake` and
  `build-cmake/sm64.o2r`. Run it again when `src/audio` changes. What it renders is what the game plays.
- `tests/courses.txt`: the same check in the running game, for all five courses.

WAV and m64 files stay out of git: a rendered track contains the game's samples.

## Writing a score

```python
from m64lib import *

s = Song(tempo=116, banks=["22", "25"], beats=4, volume=75)                 # the banks this track loads
s.instrument("bass", 6, bank=0, vol=105, pan=64, reverb=5, prio=8)          # instrument 6 of the first bank (22)
s.instrument("lead", 0, bank=1, vol=105, pan=72, reverb=25, prio=9, vib=(38, 4, 5))
s.instrument("drums", bank=0, vol=120, prio=6, drums={"kick": 15, "snare": 19})

a = s.section("A", 2)                                                       # two bars
a["lead"].play("v100 g90 D5/4. E5/8 F#5/4 A5 | [D5 F#5]/2 r/2 |")
a["bass"].play("D2/2 A2 | D2 A2 |")
a["drums"].grid("kick", "x.......x......." * 2).grid("snare", "....x.......x..o" * 2, voice=1)
a["lead"].ramp("vol", 4, 8, 105, 70)

s.play("A", loop="A")                                                       # order of the sections, and where the loop starts
if __name__ == "__main__":
    export(s, "tbt")
```

- `play`: `C#5/8` note and length (`4.` dotted, `8t` triplet, `4+16` sum), the length stays until the next one; `r` rest, `[C4 E4]` chord,
  `~` tie, `!` accent, `?` ghost note, `v96` velocity, `g80` how much of its length a note sounds, in percent, `o+12` transpose. `|` is an
  error unless it stands on a barline.
- `note(pitch, length, vel, gate, slide)` and `chord(...)` for loops, `grid` for drums: `x` hit, `X` accent, `o` ghost.
- One instrument has four voices: `voice(1)` selects the second, `rewind(beat)` moves to a place in the section.
- `ramp` and `set` automate `vol`, `pan`, `reverb`, `bend`, `vibext`; `section.set_tempo(beat, bpm)`. A tempo or volume stays in later sections,
  so set it back where the loop starts.
- Notes are written as they sound; the library corrects samples that are recorded an octave off.

### Limits

- 16 voices for music and sound effects together, 4 per instrument, 16 instruments (channels). When voices run out, the lowest `prio` loses.
  Effects have 14, so melody and bass belong at 8-10 and pads and hi-hats at 2-4. The five tracks use 6-8 voices on average.
- Notes that fade out keep their voice: long reverberant tails are what fills the 16.
- `volume` in the score has to match `sBackgroundMusicDefaultVolume`.

### Loudness

All five are at -18 LUFS (`check.py` accepts 1.5 more or less). Nine tracks of the original run from -21.6 (grass) to -12.7 (koopa road). Loudness grows
with the square of `vel`, but only linearly with `vol`. Peaks stay below -0.5 dB; jumps and coins on top can still clip for a moment, as they do
in the original courses.

### What we learned

- Drums came out too quiet in most first drafts. In the original they are 5-13 dB below the whole mix (`check.py <track> --levels`).
- Vibrato: 1 of extent is about 3.4 cents, and the original uses 0-9. The delay counts in 1/15 s.
- Some samples are out of tune. One step of `bend` is about 9.4 cents: whistle 3, pizzicato 2, strings and bell 1, acoustic bass -2.
- The engine plays 0.28 % faster than the tempo says.
- A held chord under a melody that moves to the next one is the usual source of wrong notes. `--clashes` finds the semitones; not every one is
  wrong (a suspension resolves, a passing note is short), so look at each place in `--harmony`.
- A loop needs a last bar that wants to go on: end on the dominant or with an upbeat, not with a final chord.
- Write your own tunes. After finishing one, compare its intervals with whatever it reminds you of, and change it if more than a few notes agree.

### Calm version

`Song(variation=["harp", "bass", ...])` names the instruments that remain when a level asks for `SEQ_LEVEL_TBT | SEQ_VARIATION`. All five tracks
have one, 1-4 dB quieter and without the drum kit, for indoor areas and quiet corners. No level uses it yet.

## Adding a track

1. `include/seq_ids.h`: a new id before `SEQ_COUNT`.
2. `src/audio/external.c`: its volume at the same place in `sBackgroundMusicDefaultVolume`.
3. `src/audio/custom_sequences.c`: the `__has_include` block and the `CUSTOM_SEQ` line, like the others. For a track called `abc` the data is `gSeqAbc`.
4. `expansion/music/abc.py`, ending with `export(s, "abc")`. Run it, and add the name to `TRACKS` in `check.py`.
5. `levels/<name>/script.c`: `SET_BACKGROUND_MUSIC(0x0000, SEQ_LEVEL_ABC)`. The first number is the reverb preset of the area.
6. `RECONFIGURE=1 tools/harness/build.sh`, because the build doesn't notice a new `.inc.c` by itself.

Then in the game, where `loops` and `dropped` count since the last `music`:

```sh
tools/harness/run.py -c 'boot tbt; fast on; music; press A 2; until loops >= 1 4300; music' --out <folder> --timeout 200
tools/harness/run.py -c 'boot tbt; record tbt.wav; wait 600; record off' --out <folder>
```

After a pause a long note stays silent until the next one begins, which `music` counts as `dropped`.
