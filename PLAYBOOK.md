# Modding playbook (macOS)

How to change this copy of Super Mario 64, from jump heights to textures. Run every command from the repo root (`Ghostship/`).

## Pick a route

| You want to change | Route | Rebuild the game? |
|---|---|---|
| Physics, enemies, camera, HUD, rules | [Edit the source](#1-edit-game-code) | Yes, a few seconds |
| Which objects are in a level, and where | [Edit the level script](#2-edit-a-level) | Yes |
| Textures | [Asset mod](#3-replace-textures) | No, just restart |
| Signs and character dialog | [Asset mod](#4-change-dialog) | No |
| Music | [Asset mod](#5-replace-music) | No |
| Something you can share as one file, on top of anyone's Ghostship | [C mod](#6-write-a-c-mod) | No |
| The added courses and castle rooms, or a new level of your own | [Level kit](#8-the-forgotten-wing-added-courses-and-rooms) | Yes |
| The original levels' geometry | [Blender + fast64](#7-models-and-level-geometry) | Depends |

For a personal hack, start with sections 1 and 2. This is your fork, so you can edit the game directly, which is simpler than any mod system.

Nothing here edits the ROM. The game code is C in this repo, and the art, text and sound were extracted from your ROM into `build-cmake/sm64.o2r`. Mods replace files from that archive by path.

## The basic loop

New here? Run `./play.sh path/to/rom.z64` once. It sets everything up and builds the game.

```sh
git switch -c my-hack                          # once: keep your work off main

cmake --build build-cmake --target Ghostship   # after every code change
(cd build-cmake && ./Ghostship)
```

- **Added a new `.c` file?** Run `cmake build-cmake` once before building, so it gets picked up.
- **Jump straight to a level:** press Esc, then **Dev Tools > General > Debug Mode**. It adds a level select to the main menu. The same menu has an Object Viewer, Event Debugger and Save Editor.
- **Something wrong?** Read `build-cmake/logs/Ghostship.log`.

## 1. Edit game code

| To change | Look in |
|---|---|
| Jump heights | `set_mario_action_airborne` in `src/game/mario.c` |
| Gravity | `apply_gravity` in `src/game/mario_step.c` |
| Running speed | `update_walking_speed` in `src/game/mario_actions_moving.c` |
| Mario's other moves | `src/game/mario_actions_*.c` |
| An enemy or object | `src/game/behaviors/<name>.inc.c` |
| How an object is set up (hitbox, gravity, which functions it runs) | `data/behavior_data.c` |
| HUD | `src/game/hud.c` |
| Camera | `src/game/camera.c` |
| Starting lives | `GAME_VALUE_STARTING_LIVES` in `src/game/mario.c` |

Example: a much higher triple jump. In `set_mario_action_airborne`, under `case ACT_TRIPLE_JUMP:`, change `69.0f` to `90.0f`:

```c
set_mario_y_vel_based_on_fspeed(m, 90.0f, 0.0f);
```

## 2. Edit a level

Each level's objects are listed in `levels/<folder>/script.c`. Folder names are in `levels/level_defines.h`: `bob` is Bob-omb Battlefield, `wf` is Whomp's Fortress, and so on.

Example: add a Goomba near the start of Bob-omb Battlefield. In `levels/bob/script.c`, add this line to `script_func_local_3`, above `RETURN()`:

```c
OBJECT_WITH_ACTS(MODEL_GOOMBA, /*pos*/ -5000, 200, 5500, /*angle*/ 0, 0, 0, /*behParam*/ 0, bhvGoomba, ALL_ACTS),
```

- **Models** are in `include/model_ids.h`, and **behaviors** in `data/behavior_data.c`.
- **A model only shows up if the level loads it.** If an object is invisible, compare the `LOAD_MODEL_FROM_GEO` and `JUMP_LINK(script_func_global_…)` lines with a level where it works.
- **Not everything is in `script.c`.** Many coins, trees and common enemies are "macro objects" stored in the extracted archive. You can add objects next to them here. To remove one, use the `MacroObjectOverride` event in a [C mod](#6-write-a-c-mod).

## 3. Replace textures

**Set up once.** This exports about 1,900 PNGs and takes under a minute:

```sh
TORCH=build-cmake/TorchExternal/src/TorchExternal-build/torch
$TORCH modding export baserom.us.z64 -s . -d workspace/art
sed -i '' '/\.m64$/d' workspace/art/mods/assets/modding.yml   # music crashes the import step

cat > workspace/pack_art.py <<'EOF'
# Copies only the textures you edited into workspace/my-art.
import pathlib, zipfile
art = pathlib.Path("workspace/art/mods/assets"); out = pathlib.Path("workspace/my-art")
index = art / "modding.yml"; exported = index.stat().st_mtime
o2r = zipfile.ZipFile("workspace/art/sm64.o2r")
for line in index.read_text().splitlines()[1:]:
    name, png = line.strip().split(": ", 1)
    if (art / png).stat().st_mtime > exported:
        dest = out / name; dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(o2r.read(name)); print("packed", name)
EOF

mkdir -p workspace/my-art build-cmake/mods
ln -sfn "$PWD/workspace/my-art" build-cmake/mods/my-art
```

**Then edit PNGs** in `workspace/art/mods/assets/`. Good places to start are `actors/mario/` and `textures/title_screen_bg/`.

**After each round of edits**, convert them, pack them and restart the game:

```sh
TORCH=build-cmake/TorchExternal/src/TorchExternal-build/torch
$TORCH modding import o2r baserom.us.z64 -s . -d workspace/art
python3 workspace/pack_art.py
```

- **Keep each image's original size.** Torch doesn't record a scale, so a bigger image will probably draw wrong. For HD packs, use [Retro](https://github.com/HarbourMasters/retro), which Ghostship recommends (not tested here).
- **Keep the filename**, including the `.rgba16` part, which is the N64 pixel format.
- **Don't run the export again after editing.** It overwrites your PNGs.
- **To undo a texture**, delete its file from `workspace/my-art/`.

## 4. Change dialog

Dialog numbers are in `include/dialog_ids.h`. This uses the `my-art` mod folder from section 3.

**Set up once:**

```sh
cat > workspace/set_dialog.py <<'EOF'
# usage: python3 workspace/set_dialog.py <dialog number> 'text, with \n for new lines'
import pathlib, re, struct, sys, zipfile
number, text = int(sys.argv[1]), sys.argv[2].replace("\\n", "\n")
chars = {m[1].replace("\\n", "\n"): int(m[2], 16) for m in
         re.finditer(r"^'(.+?)' = 0x([0-9A-Fa-f]{2})\s*$", pathlib.Path("charmap.txt").read_text("utf-8"), re.M)}
missing = sorted(set(text) - set(chars))
if missing: sys.exit(f"the game's font has no: {missing}")
name = f"texts/dialogs/dialog_{number:02X}"
old = zipfile.ZipFile("build-cmake/sm64.o2r").read(name)
body = bytes(chars[c] for c in text) + b"\xff"
dest = pathlib.Path("workspace/my-art", name); dest.parent.mkdir(parents=True, exist_ok=True)
dest.write_bytes(old[:73] + struct.pack("<I", len(body)) + body); print("wrote", dest)
EOF
```

**Then, for each dialog:**

```sh
python3 workspace/set_dialog.py 0 'Welcome to my hack!\nHave fun, OK?'
```

Break lines yourself with `\n`; the game doesn't wrap text.

## 5. Replace music

Drop in a WAV, MP3 or FLAC. This also uses the `my-art` folder. To replace the title theme with `~/Music/title.wav`:

```sh
mkdir -p workspace/my-art/custom/music workspace/my-art/sound/sequences
cp ~/Music/title.wav workspace/my-art/custom/music/title.wav
echo '<Sequence Version="0" ID="2" CustomFormat="wav" Path="custom/music/title.wav"/>' \
  > workspace/my-art/sound/sequences/menu_title_screen
```

- **`ID`** is the song's number in `include/seq_ids.h`. Title is 2 and the grass level theme is 3.
- **The file you write** must have the original song's name and no extension. List the names with `unzip -l build-cmake/sm64.o2r | grep sound/sequences`.
- **`CustomFormat`** is `wav`, `mp3` or `flac`. The track loops from start to end.

For single sound effects there is `tools/sample_editor.py`. It needs `brew install python-tk@3.14` first (not tested here).

## 6. Write a C mod

A C mod is a small program the game compiles when it starts. It changes the game through events, without touching the source, so other people can use it.

### Make one

```sh
cp -R workspace/template workspace/my-hack
rm workspace/my-hack/src/demo.c
sed -i '' 's/"Demo Mod"/"My Hack"/' workspace/my-hack/manifest.json

cat > workspace/my-hack/src/my_hack.c <<'EOF'
#include "mod.h"

#include "sm64.h"
#include "game/level_update.h"
#include "game/print.h"
#include "port/events/Events.h"

static void on_game_value(IEvent* event) {
    GameValue* ev = (GameValue*) event;
    if (ev->id == GAME_VALUE_STARTING_LIVES) {
        *ev->value = 9;
    }
}

static void on_draw(IEvent* event) {
    print_text(20, 20, "MY HACK");
}

MOD_INIT() {
    REGISTER_LISTENER(GameValue, EVENT_PRIORITY_NORMAL, on_game_value);
    REGISTER_LISTENER(RenderGamePost, EVENT_PRIORITY_NORMAL, on_draw);
}

MOD_EXIT() {
}
EOF

cmake -S workspace/my-hack -B workspace/my-hack/build -GNinja
cmake --build workspace/my-hack/build
mkdir -p build-cmake/mods
ln -sfn "$PWD/workspace/my-hack/output" build-cmake/mods/my-hack
```

After an edit, run the `cmake --build workspace/my-hack/build` line again and restart the game. **Mods > Reload Scripts** in the Esc menu should also do it without a restart.

- **Every event you can hook:** `src/port/events/EVENTS.md`
- **Rules you can override** (star counts, boss health, lives): the `GAME_VALUE_*` list in `src/port/events/list/GameEvent.h`
- **Menus, settings, saves, new behaviors:** `docs/scripting.md`
- **Make helper functions `static`**, so their names can't clash with the game's.

## 7. Models and level geometry

This section is about the *original* levels. For the added ones, or to build a new one, use [section 8](#8-the-forgotten-wing-added-courses-and-rooms), which is much easier. None of what follows was tested for this playbook.

Geometry isn't in this repo as source; it lives in the extracted archive. Ghostship points to [its fork of fast64](https://github.com/HarbourMasters/fast64), a Blender add-on (Blender 3.2 to 5.1.2) that exports SM64 models and levels. Get comfortable with sections 1 and 2 first, then try one small prop before a whole level.

## 8. The Forgotten Wing: added courses and rooms

Five courses with seven stars each (155 stars in total), behind three new doors in the castle.

| Room | Where | Stars | Course |
|---|---|---|---|
| Nursery | Forgotten Wing, through the new door in the lobby, left of the entrance | 0 | 16 Toybox Tumble (`tbt`) |
| Conservatory | Forgotten Wing | 5 | 17 Windmill Hollow (`wmh`) |
| Royal kitchen | Forgotten Wing | 10 | 18 Sweet, Sweet Summit (`sss`) |
| Old cellar | basement, so you need Bowser's first key too | 15 | 19 Midnight Carnival (`mnc`) |
| Observatory | second floor, so you need Bowser's second key too | 35 | 20 Starlight Orrery (`slo`) |

**See everything without earning it:** turn on **Dev Tools > General > Debug Mode** (press Esc) and start the game. The level select lists the new courses as 15 to 19; Z and R choose the act, A starts. It plays on save file 4.

**Saves:** old save files load with all their stars. Once this version has saved a file, an unmodified Ghostship refuses it, so keep a copy of `build-cmake/saves/` if you go back and forth.

### Change something

A level is a Python script that Blender runs. Objects, coins and enemies are in it as well.

```sh
open -e expansion/levels/tbt/build.py                       # edit
blender -b --python expansion/levels/tbt/build.py           # build the level
tools/harness/build.sh                                      # build the game
tools/harness/run.py -c 'boot tbt 1; wait 60; shot a.png' --out /tmp/shots   # look at it
```

- **How the kit works, and how to add a level:** `expansion/README.md`
- **What is where in each course, and what's left to do:** `expansion/levels/<name>/NOTES.md`
- **Star names and signs:** `src/port/text/<name>.inc.h`
- **How moving things and enemies behave:** the other `.c` files in `levels/<name>/`. Warps and areas are in its `script.c`
- **Music:** scripts in `expansion/music/`, output in `src/audio/custom/`
- **Never edit** `levels/<name>/<name>_assets.inc.c`. The next build overwrites it.

### Test it without playing

`tools/harness/run.py` plays the game from a script, hidden and fast, and takes screenshots. All commands are in `tools/harness/README.md`. Each course has tests that win every star with ordinary controls:

```sh
tools/harness/run.py expansion/levels/tbt/tests/<test>.txt --out /tmp/shots
```

## Save and share

**Code changes** (sections 1 and 2) are normal commits:

```sh
git add -p && git commit -m "Higher triple jump"
git push -u origin my-hack
```

**Everything in `workspace/` is ignored by git**, apart from the template, so it isn't backed up when you push. To version a C mod, make its folder a separate repo: run `git init` in `workspace/my-hack`, then `gid_mah`.

**To share a mod as one file**, zip the folder's contents. Players drop the file into their `mods/` folder:

```sh
(cd workspace/my-hack/output && zip -qr ../../my-hack.o2r .)
(cd workspace/my-art && zip -qr ../my-art.o2r .)
```

**Never publish Nintendo's files.** This fork is public. Don't commit or share your ROM, `sm64.o2r`, or anything in `workspace/art/`. Only share textures and music you made yourself; a lightly edited original is still Nintendo's art.

## Playing existing romhacks

You can't load just any patched `.z64`. Ghostship needs a "recipe" for each hack, and this repo includes none, although its docs mention Star Road and Super Mario 74. If you find a recipe package, `docs/romhacks/PLAYING.md` explains how to use it.

## When it breaks

| Symptom | Cause |
|---|---|
| `file 'bt-log.o' not found` | That Ghostship build lacks this fork's fix in `src/port/Engine.cpp` (`-g` removed from `buildOptions`). Expect this on Macs running the official build. |
| `Failed to build <mod>` in the log | A C error in the mod. The log line above it has the line number, which refers to `output/dist/<file>.c`. |
| `torch modding import` crashes | Music is still listed in `modding.yml`. Run the `sed` line from section 3. |
| A texture didn't change | `pack_art.py` didn't list it. Save the PNG again, then run both commands again. |
| A new `.c` file is ignored | Run `cmake build-cmake`, then build. |
| You want the plain game back | Take the mod's link out of `build-cmake/mods/`, or turn it off in the **Mods** menu if it has a `manifest.json`. |
| Mods vanished | `build-cmake/` was deleted. Your files are still in `workspace/`; make the links again. |
