# The castle: rooms, doors, paintings

Three doorways cut into blank walls of the original castle lead to three new areas of LEVEL_CASTLE.

| Area | Rooms | Way in | Paintings |
|---|---|---|---|
| 4 Forgotten Wing | 1 gallery, 2 nursery, 3 conservatory, 4 royal kitchen (20, 21, 22: thresholds under the doors to 2, 3, 4) | lobby wall L1, door (-2100, 0, 1027) | 0 Toybox Tumble (room 2), 1 Windmill Hollow (room 3), 2 Sweet, Sweet Summit (room 4) |
| 5 observatory | 1 | second floor, wall U1, door (-2467, 1203, 918) | 3 Starlight Orrery |
| 6 old cellar | 1 | basement, wall B1, door (-814, -1279, 2856) | 4 Midnight Carnival |

## Doors with a number

| Door | Stars | Refusal | Save flag |
|---|---|---|---|
| gallery, nursery | 0 | | |
| conservatory | 5 | dialog 171 | bit 21 |
| royal kitchen | 10 | 172 | bit 22 |
| old cellar | 15 | 240 | bit 23 |
| observatory | 35 | 241 | bit 31 |

The cellar and the observatory also lie behind the original's two key doors. No free bit for a further door is left in the save flags.
A door opens as in the original: enough stars, the star flies into the door, dialog 38, then it stays open.
The star that is enough for a door is announced once after the save menu (242 for 5 and 10, 246 for 15, 247 for 35).

What leads to the wing: light under each of the three doors in the original rooms (moon, stars, embers), now and then somebody walks past behind it, and from
the first star on the Toad next to the lobby door talks about it (179). Asked again he says what he says in the original (133).

## Files

| File | |
|---|---|
| `build.py` | builds everything: `blender -b --python expansion/levels/castle/build.py`, 10 s, then `tools/harness/build.sh` |
| `gallery.py`, `nursery.py`, `conservatory.py`, `kitchen.py`, `observatory.py`, `cellar.py` | one room each: `materials(L)`, `models(L)`, `build(L, area)` |
| `shell.py` | walls with holes, doorways, rails, picture frames, `Room` (`Room.painting` makes picture strip, wobble and warp floors, exit nodes) |
| `textures.py` | all painted textures; preview: `python3 textures.py out.png [first]` |
| `paintings.py` | the five pictures and the portrait of Mario (`hero`); preview: `blender -b --python paintings.py -- <folder> [names]`. Each shows what is in its course: when a course changes, look at it again |
| `doorways.py` | the cuts in the original walls, and the light under the doors: `python3 doorways.py` |
| `levels/castle_inside/wing_{assets,doorways,pictures}.inc.c`, `wing_assets.h` | **generated**, don't edit |
| `levels/castle_inside/wing.c`, `wing.h` | areas, painting structs, star doors, exit table |
| `levels/castle_inside/wing_objects.c/.h`, `wing_behaviors.c` | what moves |

Blender exits with 0 even when the script has crashed: use `--python-exit-code 1` before you trust a build.

How walls hold (every one of these has let Mario out into the void or into the next room before):

- **There is no floor outside the rooms**, and no death plane under them either. Where there is no floor at all the game takes Mario's step back, however thin the wall is; the
  original castle relies on that. `OUTLINES` in `build.py` has the outline of each room; `trim()` cuts all invisible floors off there and
  prints `floor behind the walls ...` for what is left. Only sills and ways on may be in that list.
- **No backs of furniture along a wall.** They push Mario (within 50) and the camera (within 100) out through the wall. `trim()` leaves them out and makes
  invisible `..._solid` bodies less than 102 away from a wall grow up to it. A narrow gap between a visible body and the wall needs a filler (`r2_blocks_solid`).
- **No walls that overlap.** The game adds up the pushes of all walls in reach: two boxes that overlap push twice as far.
- **A sloped dome is a ceiling**, and a ceiling doesn't stop who comes from the side. The observatory has upright walls in front of it (`dome_foot`), and
  round the balcony (`slit_pane`): the balustrade there is only a picture.

What helps when building a room (`shell.py`):

- `Room.pane()`: every `Wall.window()` in reach needs one. The glass one sees is only a picture, and behind it is nothing, or the next room. It keeps the camera out of the recess, too;
  `Room.no_camera()` does only that, for holes Mario goes through (mouse holes, the cellar's den).
- `SURFACE_CAMERA_BOUNDARY` stops the camera and nobody else. `Room.painting()` puts one into the hole of each picture; others are round the cake and the pans, over the
  observatory's desk and along the front of the train's shelf. Without them the camera stands inside the thing.
- `Lowered(area, dy)`: a whole room at another height. The kitchen lies 102.4 below its door, so its world heights are those in `kitchen.py` minus 102.4.
- `balustrade()`, `Room(..., moods={material: colour})` for single materials that need other light than the room, a fourth element in a wall's band shifts its texture.
- Solid boxes reach down to the floor: a low underside is a ceiling that squashes Mario.
- A painting's two halves of 64 x 32 share row 31 (64 x 63 in all). With 64 x 64 the filter shows a cut in the middle.

A new model `L.model("name")` needs an id `MODEL_WING_NAME` in `wing_objects.h`; the loading code is generated. Ids 0x3A-0x5B are in use except 0x44; 0x44 and
0x5C-0x63 are still free in the castle. Common models of `script_func_global_1` (signposts, trees) are **not** loaded in the castle.

## Contracts with the courses

| Course | Star exit 0xF0 to | Death exit 0xF1 to | "Exit course" to |
|---|---|---|---|
| tbt | 4 / 0x32 | 4 / 0x64 | 4 / 0x1F |
| wmh | 4 / 0x33 | 4 / 0x65 | 4 / 0x20 |
| sss | 4 / 0x34 | 4 / 0x66 | 4 / 0x21 |
| mnc | 6 / 0x32 | 6 / 0x64 | 6 / 0x1F |
| slo | 5 / 0x32 | 5 / 0x64 | 5 / 0x1F |

The two nodes 0xF0 and 0xF1 live in `levels/<course>/script.c`, which belongs to the courses. Until those scripts name the nodes above, stars and deaths lead to the
original Bob-omb room. "Exit course" needs nothing from the courses: `castle_wing_exit_course()` in `wing.c`.

## Changes to the engine

- `surface_load.c`: an area can have a second collision stream (floors behind the new doors).
- `interaction.c`, `save_file.h`, `SaveEditor.h`: doors for 5, 10, 15 and 35 stars with their own dialogs and save flags, also on doors that lead to another area.
- `save_file.h`: `TOTAL_STAR_COUNT` (155), used by `bowser.inc.c`: his last words are 121 with fewer, 243 with all of them.
- `mario_misc.c`: Toads ask `castle_wing_dialog()` in `wing.c` which dialog it is today. `mario_actions_cutscene.c`: the announcements for 5, 10, 15 and 35 stars.
- `file_select.c`: the score screen says with "R - MORE" and "L - BACK" that there is a second page.
- The original's other checks for 120 stars are unchanged on purpose: Yoshi, the cannon to the roof and the fat penguin still come with 120 of the 155.
- `level_update.c`: "Exit course" and the castle jingle for the new areas.
- `paintings.c`: painting group 3; no crash when Mario is over no floor at all.
- `camera.c`: fixed cameras in the two hideaways (area 4 and 6), height and distance as in the haunted house; when Mario comes out of one of them the camera
  waits for him in front of the hole (`cam_castle_wing_leave_nursery_den`, `cam_castle_wing_leave_cellar_den`), otherwise it would stay behind the wall.
- `levels/castle_inside/script.c`: includes, models, three doors, three areas. The original collision and display lists are cut when the level loads.

## Objects

First byte = `(params >> 24)`, second byte = `(params >> 16)`.

| Behavior | Parameters |
|---|---|
| `bhvWingSpin` | 1st: bobbing height, 2nd: signed yaw per frame / 4. Orrery, armillary sphere, mobile, balloon, dust, sky behind the slit |
| `bhvWingTrain` | 2nd: 0 engine, 1 and 2 wagons. The loop is written down twice: `TRACK` in `nursery.py`, `TRAIN_*` in `wing_objects.c`; so is the distance of 148 between the cars, which is also the length of their collision: a gap squashes Mario |
| `bhvWingRockingHorse` | rocks when ridden; after 12 rocks a 1-up |
| `bhvWingSheet` | dust sheet that moves only behind Mario's back; hitting it gives 5 coins and a 1-up. It keeps out of the line from the camera to Mario, waits beside him, laughs and returns to its plinth. It is gone at once when Mario is within 600 of a door, talks, or holds a star |
| `bhvWingLeaves`, `bhvWingLeaf` | leaves out of the Windmill Hollow picture |
| `bhvWingDangle` | 1st: swing, 2nd: 1 pan (rings when Mario's head hits it), 2 lamp with its pool of light |
| `bhvWingFlicker` | 1st: how much, in percent. Flames |
| `bhvWingStove`, `bhvWingSpark` | 1st: as above. Glow in front of the stove, sparks |
| `bhvWingFountain`, `bhvWingRing` | sound of the fountain, rings where the water comes down. The fountain is low on purpose: from the door it stands in front of the painting |
| `bhvWingTelescope`, `bhvWingScopeWheel` | the telescope follows the sky, one tooth of its wheel every 48 frames, six teeth to each side. It is an object with moving collision, not part of the room |
| `bhvWingDoorLight`, `bhvWingFootsteps` | light under a door, the shadow that walks past every 420 frames |
| `bhvWingHero` | portrait of Mario in the oval frame, only with all 35 stars of the wing |

## Secrets

Gallery: the sheet on the third plinth. Nursery: 1-up and five coins behind the mouse holes (by train or along the shelf), the horse. Conservatory: up a palm,
coins on the beam, 1-up in the hanging basket below it. Kitchen: 1-up on top of the cake; from its third tier one can jump to the coins on the mantelshelf. Observatory: up the telescope, 1-up on the balcony in the slit.
Cellar: a den behind the barrels in the west aisle, at (-1100, 0, 470).

With all 35 stars of the wing a portrait of Mario hangs in the oval frame of the gallery; plaque and Toad know about it.

Dialogs (`src/port/text/castle.inc.h`), all numbers of 170-179 and 240-247 are used:

| | |
|---|---|
| 170, 245 | gallery Toad; with all 35 stars |
| 171, 172, 240, 241 | locked doors: 5, 10, 15, 35 |
| 173-177 | Toads in nursery, conservatory, kitchen, observatory, cellar |
| 178, 244 | plaque in the gallery; with all 35 stars |
| 179 | lobby Toad |
| 242, 246, 247 | "You now have ... Stars": 5 and 10, 15, 35 |
| 243 | Bowser, all 155 stars |

## Tests

`python3 tools/harness/run.py expansion/levels/castle/tests/<name>.txt --out <folder> --timeout 500`

| Test | |
|---|---|
| `gates.txt` | every door with a number: closed with one star less, open with enough, stays open; one star door and one key door of the original |
| `saves.py` | `python3 expansion/levels/castle/tests/saves.py <folder>`: a star of each new course through the real save menu, quit, load through title and file select, counters, score pages, pause screens, doors stay open; an old save file with 120 stars; Bowser's last words with 120 and 155. Look at the pictures, too |
| `milestones.txt` | the announcements at 5, 10, 15 and 35 stars. **Needs a `bhvStar` in act 1 of the courses**, like `paintings.txt` and `saves.py` |
| `toads.txt` | lobby Toad without and with stars; gallery Toad and plaque with all: look at the pictures |
| `doors.txt` | every new door in both directions, star doors with their ritual |
| `leaves.txt` | the four doors with a number from the side: their leaves swing open and shut. Look at the pictures |
| `windows.txt` | Mario flies against every window, low and high, and stays in the room |
| `paintings.txt` | each painting: in, out by dying, by star, by pause menu. **Needs course scripts with the exits above and a `bhvStar` in act 1** |
| `session.txt` | from the castle grounds on foot into the wing and into each course. **Needs the finished courses**: scripts that place objects without loading their models crash here, and only here, because the models of the grounds are gone from memory |
| `walls.txt` | the places where Mario once got out or was squashed: jump kicks along the wall from the four bookcases, over the balcony's parapet, along the whole train, between train and wall, thin spots in cellar, gallery and kitchen |
| `monkey.py` | `python3 expansion/levels/castle/tests/monkey.py <folder> --runs 4`: random moves in nine places, two games at a time, about 2 seconds a run. Fails when Mario is outside of a room, in the next one without a door, over no floor, squashed, or dead. Lines with CAMERA are only a hint. **Run it after every change to a room's collision** |
| `secrets.txt` | train, dens, horse (it never squashes Mario), sheet (hit, waiting beside him, gone at the 5-star door), palms, beam and basket, cake and mantelshelf, telescope |
| `dialogs.txt` | locked doors in the gallery, plaque, six Toads: look at the pictures (the doors with 15 and 35 are in `gates.txt`) |
| `vanilla.txt` | original castle: 13 doors both ways, 6 warp doors, 14 paintings |

Traps when writing tests:

- Boot with `boot LEVEL_CASTLE 0`. A file that has just been loaded is in act 0, and an object that is only there in acts 1-6 is missing then
  (that's why everything in the wing has `ALL_ACTS_MACRO`). `paintings.txt` and `milestones.txt` start in act 1, because the harness skips the star select.
- A star door opens only after dialog 38 is closed; Mario has four lives.
- A course starts with up to five pages of text, and time stands still until they are read: `press A`, `wait 30`, five times.
- `stars` only adds stars, it never takes any away.
- `action` is compared without its flags: 1 stands still, 0x105 reads, 0x127 save menu.
- `tp` moves the camera by as much as Mario: near a wall it may start behind it. Turn Mario's back to the middle of the room. A `dir` still held goes on after a `warp`: `stop` first.
- To talk to a Toad: `tp` 130 to 180 in front of him, `dir` towards him for 16 frames, then `press B`.

## Left to do

- Coins and 1-ups come back whenever the area is entered again, as everywhere in the castle.
- The camera can still end up behind furniture in narrow corners (between the cellar's crates and pillars), as in the original castle's small rooms.
- Now and then the camera is squeezed through a wall when Mario runs towards it in a corner: 25 times in 270 runs of `monkey.py`, mostly 1 to 3 seconds, the longest 9. One sees
  black beside the room and picture frames from behind; Mario stays in the picture, nothing happens to him, and the camera comes back by itself. Places: north-east corner of the gallery, north and
  east wall of the nursery (also from the train's shelf), the doorway
  behind him when he turns round just after leaving the kitchen, corners of the observatory, the cellar's west wall at z 600 to 740. A cure would be a check in `camera.c` (is there a floor of
  Mario's room under the camera?), which concerns all levels.
