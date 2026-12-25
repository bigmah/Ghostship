# The castle: rooms, doors, paintings

Three doorways cut into blank walls of the original castle lead to three new areas of LEVEL_CASTLE.

| Area | Rooms | Way in | Paintings |
|---|---|---|---|
| 4 Forgotten Wing | 1 gallery, 2 nursery, 3 conservatory, 4 royal kitchen (20, 21, 22: thresholds under the doors to 2, 3, 4) | lobby wall L1, door (-2100, 0, 1027) | 0 Toybox Tumble (room 2), 1 Windmill Hollow (room 3), 2 Sweet, Sweet Summit (room 4) |
| 5 observatory | 1 | second floor, wall U1, door (-2467, 1203, 918) | 3 Starlight Orrery |
| 6 old cellar | 1 | basement, wall B1, door (-814, -1279, 2856) | 4 Midnight Carnival |

The conservatory's door asks for 5 stars, the kitchen's for 10; every other door is open from the start.

## Files

| File | |
|---|---|
| `build.py` | builds everything: `blender -b --python expansion/levels/castle/build.py`, 10 s, then `tools/harness/build.sh` |
| `gallery.py`, `nursery.py`, `conservatory.py`, `kitchen.py`, `observatory.py`, `cellar.py` | one room each: `materials(L)`, `models(L)`, `build(L, area)` |
| `shell.py` | walls with holes, doorways, rails, picture frames, `Room` (`Room.painting` makes picture strip, wobble and warp floors, exit nodes) |
| `textures.py` | all painted textures; preview: `python3 textures.py out.png [first]` |
| `paintings.py` | the five pictures; preview: `blender -b --python paintings.py -- <folder> [names]` |
| `doorways.py` | the cuts in the original walls |
| `levels/castle_inside/wing_{assets,doorways,pictures}.inc.c`, `wing_assets.h` | **generated**, don't edit |
| `levels/castle_inside/wing.c`, `wing.h` | areas, painting structs, star doors, exit table |
| `levels/castle_inside/wing_objects.c/.h`, `wing_behaviors.c` | what moves |

A new model `L.model("name")` needs an id `MODEL_WING_NAME` in `wing_objects.h`; the loading code is generated. Ids 0x3A-0x4F are in use except 0x44; 0x44 and
0x50-0x53 are still free in the castle. Common models of `script_func_global_1` (signposts, trees) are **not** loaded in the castle.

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
- `interaction.c`, `save_file.h`: doors for 5 and 10 stars with their own dialogs and save flags (bits 21 and 22).
- `level_update.c`: "Exit course" and the castle jingle for the new areas.
- `paintings.c`: painting group 3.
- `camera.c`: fixed cameras in the two hideaways (area 4 and 6), height and distance as in the haunted house.
- `levels/castle_inside/script.c`: includes, models, three doors, three areas. The original collision and display lists are cut when the level loads.

## Objects

First byte = `(params >> 24)`, second byte = `(params >> 16)`.

| Behavior | Parameters |
|---|---|
| `bhvWingSpin` | 1st: bobbing height, 2nd: signed yaw per frame / 4. Orrery, armillary sphere, mobile, balloon, dust, sky behind the slit |
| `bhvWingTrain` | 2nd: 0 engine, 1 and 2 wagons. The loop is written down twice: `TRACK` in `nursery.py`, `TRAIN_*` in `wing_objects.c` |
| `bhvWingRockingHorse` | rocks when ridden; after 12 rocks a 1-up |
| `bhvWingSheet` | dust sheet that moves only behind Mario's back; hitting it gives 5 coins and a 1-up, reaching him it laughs and returns to its plinth |
| `bhvWingLeaves`, `bhvWingLeaf` | leaves out of the Windmill Hollow picture |
| `bhvWingDangle` | 1st: swing, 2nd: 1 pan (rings when Mario's head hits it), 2 lamp with its pool of light |
| `bhvWingFlicker` | 1st: how much, in percent. Flames |

## Secrets

Gallery: the sheet on the third plinth. Nursery: 1-up and five coins behind the mouse holes (by train or along the shelf), the horse. Conservatory: 1-up in the upper
bowl, coins on the beam between the palms. Kitchen: 1-up on top of the cake, coins on the rim of the hood. Observatory: up the telescope, 1-up on the balcony in the slit.
Cellar: a den behind the barrels in the west aisle, at (-1100, 0, 470).

Dialogs (`src/port/text/castle.inc.h`): 170 gallery Toad, 171 and 172 locked doors, 173 nursery, 174 conservatory, 175 kitchen, 176 observatory, 177 cellar,
178 plaque in the gallery. 179 is free.

## Tests

`python3 tools/harness/run.py expansion/levels/castle/tests/<name>.txt --out <folder> --timeout 500`

| Test | |
|---|---|
| `doors.txt` | every new door in both directions, star doors with their ritual |
| `paintings.txt` | each painting: in, out by dying, by star, by pause menu. **Needs course scripts with the exits above and a `bhvStar` in act 1** |
| `secrets.txt` | train, dens, horse, sheet, palms and beam, cake, telescope |
| `dialogs.txt` | locked doors, plaque, six Toads: look at the pictures |
| `vanilla.txt` | original castle: 13 doors both ways, 6 warp doors, 14 paintings |

Traps when writing tests: boot with `boot LEVEL_CASTLE 1`; a star door opens only after dialog 38 is closed; Mario has four lives.

## Left to do

- Coins and 1-ups come back whenever the area is entered again, as everywhere in the castle.
- The camera can end up behind furniture in narrow corners (behind the teddy, between crates), as in the original castle's small rooms.
