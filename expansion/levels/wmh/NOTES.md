# 17 Windmill Hollow (`wmh`)

A valley in October, ten minutes before sunset. This file is for whoever works on the course next: first what is there, then
what the machines, enemies and stars need. Coordinates are game units, +y up, north is -z, yaw 0 faces +z (south).

## State

Done: both areas (terrain, buildings, textures, light, sky, fog, water, collision, camera), warps, signs, coins, red coins,
blue coins, 1-ups, hearts, teleports, all models of the machines at their places (solid, standing still).
**Not there yet: moving machines, enemies, the six stars.** Until then the stars' places are only marked in `plan.py` (`STARS`).

## Files

| File | Content |
|---|---|
| `plan.py` | Every coordinate the rest uses. `python3 plan.py out.png` draws the map |
| `build.py` | Materials, light, land, water; runs the next three files in its own namespace. `-- --census` lists triangles, `-- --maze` prints the maze |
| `land.py` | The ground as one height function with regions cut into it, painted roads, cast shadows |
| `things.py` | Buildings, fields, maze, trees, woods, machine models and their places |
| `inside.py` | Area 2 |
| `populate.py` | Coins, signs, 1-ups, warps, poles. New objects that need no code go here (`a.obj` area 1, `b.obj` area 2) |
| `props.py`, `art.py` | Meshes and painted textures (`python3 art.py out.png` = contact sheet) |
| `tests/make.py` | Writes the harness scripts in `tests/` |
| `levels/wmh/` | `script.c`, `wmh_models.h`, `behaviors.c`, `objects.c`; `wmh_assets.*` and `wmh_skybox.c` are generated |

## Area 1, the valley (16200 x 16200, water at y 0)

```
            maze NW            Old Stone N              waterfall, shelf NE
        (-4860,-4760)         (-380,-5980)                (5330,-6850)
   pumpkin patch W            WINDMILL HILL             watermill, wheel E
        (-5150,330)            (0,-1300)                  (4790..6150,-1400)
   west bridge  millpond SW   covered bridge             barn, silo, balloon SE
 (-5650,3975)  (-3250,3700)     (700,2950)                 (5250,2950)
                             START (480,920,5560)
```

| Zone | Where | Notes |
|---|---|---|
| Start hill | (480, 920, 5560), yaw 180 | Boarded tunnel behind it. Road down to the covered bridge |
| Covered bridge | x 700, z 2160..3740, deck y 270 | Close camera inside. Red coin on the ridge (y 910): climb the tree at (1290, 2060), jump off the trunk |
| Hill | centre (0, -1300) | Terraces y 560 (r 2900), 900 (r 2360), 1240 (r 1830), 1560 (r 1320); ramps south, west, north, east, walked clockwise |
| Windmill | (0, 1560, -1300) | Door south (warp 1). Gallery y 2740, r 480..850, railing open at -15..45 degrees (sails) and 195..225. Nest on the cap y 3590, r 236. Sails' hub (0, 3210, -370) |
| Watermill | x 4790..6150, z -2150..-650 | Terrace ("loft") y 1150 on its west side; steps down to the head deck (4100..5000, 1200, -2760..-2360) |
| Flume | (4560,1200,-2740) to (4260,1290,-6100) | Walkable trough from the head deck to the shelf |
| Hanging bridge | (4110,1200,-2560) to (1720,1240,-1880) | Head deck to the third terrace |
| Shelf | y 1290, z -6660..-7050, x 3800..6750 | Path behind the waterfall, 1-up at its east end |
| Barn | 1300 x 1700 round (5250, 2950) | Bale stack (3970, 3450), shed roof, bale on it, main roof, ridge y 1470, landing stage y 1476, z 680..2360 |
| Silo | (6300, 2250) | Ladder = pole on its south-east side, 1-up on the dome (y 1951) |
| Stubble field | round (2480, 3420) | Hay bales (r 165), blue coin switch, six blue coins |
| Millpond | (-3250, 3700), 1480 x 1020 | Island y 25, dock at (-3000, 4800), boat |
| Pumpkin patch | (-5150, 210, 330), half sizes 1480 x 1380 | Stone wall with gates: south (-5300, 1710), east (-3670, 330). Big pumpkins along the edge |
| Maze | corner (-6600, -6500), 6 x 6 cells of 580, y 190 | Corn 330 high, close camera. Cell (c, r) has its centre at (-6600+580(c+.5), -6500+580(r+.5)) |
| Old Stone | (-380, 2350, -5980), r 400 | Can't be climbed: only by balloon |
| Mushroom rings | (-5200, 372, 6300) and (2450, 259, -6250) | Fading warps 3 and 4 |

Edges: cliffs and wooded steps all round. Over the rim stands a wall that only Mario feels (`edge` in `things.py`, up to y 5600,
no camera collision), so nobody gets out, not from the shelf either. The camera flies through the cliffs on purpose: seen from
behind they are invisible.

Camera: `CAMERA_MODE_RADIAL` round the windmill, about 1000 further out than Mario. So tall things belong on the side of a road
that faces the hill; one of ten points on the roads has a tree in the line of sight, more should not be added.

Maze: in from the south at cell (5,5), out by the back door in the east at (5,0). Way to the heart (the four middle cells): (5,5)
(5,4) (5,3) (4,3) (4,2) (4,1) (3,1) (3,0) (2,0) (2,1) (1,1) (1,0) (0,0) (0,1) (0,2) (1,2) gate (2,2). Way to the switch: from
(1,2) on to (1,3) (0,3) (0,4) (1,4) (2,4) (2,5) (1,5) (0,5). The gate is the only way into the heart.

## Area 2, inside the windmill (shaft of radius 1400 round (0, 0), floor y 0)

Angles: 0 = south (+z), 90 = east. The camera (radial round the axle) looks in through the wall: walls are drawn from inside only
and don't stop it. Way up, every step walked with the harness while the machines stood still:

| y | What | Where |
|---|---|---|
| 0 | door 1, millstones (upper one is a machine), hopper | south; stone r 400, top y 180 |
| 0..900 | stairs 1 | 34..128 degrees, r about 1190 |
| 900 | landing 1 | 128..212 |
| 900..1220 | stairs 2, broken off | 212..250 |
| 1390 | gear `mid`, r 390 | (-908, 243) |
| 1570 | `great` wheel on the axle, r 610 | (0, 0) |
| 1750 | `pinion`, r 235 | (746, 466) |
| 1890 | landing 2 | 78..188 |
| 1890..2480 | stairs 3 | 188..246 |
| 2480 | landing 3 | 246..290 |
| 2640, 2800 | hoist 0 and hoist 1, pallets 340 wide | (-807, 608) and (-401, 861) |
| 2960 | gallery, r 760..1370, door 2 in the east | -4..136 degrees |
| 2910 | cross beam to a 1-up | from 45 degrees (gap in the railing 35..54) to 225, r 1180 |

A fall from the top costs energy but never the life with full power. The gears mesh: `mid`/`great` and `great`/`pinion` touch, so
neighbours have to turn in opposite directions, speeds as 1/radius.

## Machines to build

They stand at their places as `bhvWmhStill` (`levels/wmh/behaviors.c`): solid, second parameter byte = shape in
`sStillShapes` (`objects.c`): 1 gear_mid, 2 gear_great, 3 gear_pinion, 4 brake_wheel, 5 runner_stone, 6 hoist, 7 sails,
8 sail_plank, 9 wheel, 10 balloon, 11 maze_gate. Replace the behavior in `things.py`/`inside.py` (search `still(` and `STILL(`)
and delete `bhvWmhStill` when nothing uses it any more. A platform carries Mario only by `oVelX/oVelZ` and `oAngleVel*`.

| Machine | Suggestion |
|---|---|
| Sails | Hub (0, 3210, -370), turn about z, east side rising, about 0x40 a frame (34 s a turn). Four planks, pins at r 1060 in the plane z -200, always level; standing surface 170 below the pin, 430 x 250. Speed of a plank 6.5 a frame. From the gallery's opening a plank on the rising side, 30 degrees below the horizontal (x 918, y 2510), is 230 lower with a gap of 520: one running jump. A plank at the very top (y 4100) or 30 degrees past it (x -530, y 3960) is 510 or 370 above the nest, gap 740 or 860. These are sums, not tried with moving sails. The lattice arms are solid as well; make them pass through Mario if they knock him off |
| Water wheel | Centre (4565, 470, -1400), r 790, 340 wide (x), 12 paddles, turns about x, **south side rises**. Mario swims in from the south through the race (x 4365..4790, floor y -430), stands on a paddle and steps off east onto the loft (y 1150, x 4790). 0x60 a frame is about 23 s a turn |
| Balloon | Stage (5250, 1476, 1520) to the Old Stone: stop at about (-8, 2350, -5484), rim against the plateau. The straight line stays 2500 away from the windmill; rise to about 2900 on the way. Basket 380 x 380, walls 120, open towards +z. Wait for Mario, wait at the stone, come back empty when he is gone |
| Hay bales | `MODEL_WMH_HAY_BALE`, r 190, 330 long, axis along x, centre at the origin. The start road (z 5300 down to 4000) or the yard road (1600,760,5520) down to (3560,232,2950) are the slopes for rolling |
| Wind | `MODEL_WMH_LEAF`. On top terrace, hanging bridge and nest; the text of dialog 199 expects wind at the Old Stone |
| Maze gate | Stands open at (-5220, 190, -5230). Closed: (-5440, 190, -5050), yaw 90. Purple switch in cell (0,5) = (-6310, 190, -3310) |
| Works in area 2 | gears about y, runner stone about y, brake wheel (0, 3790, 260) about z in step with the sails; hoist 0 between y 2480 and 2800, hoist 1 between 2640 and 2960, in opposite phase |

## Stars

Param = index << 24. Names and promises are in `src/port/text/wmh.inc.h`.

| Index | Star | Place | How |
|---|---|---|---|
| 0 | TO THE TOP OF THE WINDMILL | (-690, 2990, -1300), gallery west | `bhvStar`. Up through area 2, out of door 2, round the gallery (walked: free) |
| 1 | LEAP FROM SAIL TO SAIL | (0, 3950, -1300), nest | `bhvStar`. Gallery, plank, nest |
| 2 | LOST IN THE CORN MAZE | (-4860, 450, -4760), heart | `bhvStar` over the scarecrow's mound; gate and purple switch |
| 3 | RED COINS OF MILL RIVER | (-3250, 330, 3700), island | `bhvHiddenRedCoinStar`, all eight reds are placed |
| 4 | TROUBLE IN THE PUMPKIN PATCH | (-5150, 520, 330) | Wiggler, see below |
| 5 | BALLOON OVER THE HOLLOW | (-380, 2620, -5980) | `bhvStar` on the Old Stone |

100 coins: 154 are placed in area 1 (reds and blues counted), 33 in area 2, without any enemy.

Wiggler: `MODEL_WIGGLER_HEAD`, `bhvWigglerHead`, param 0x04000000, needs `JUMP_LINK(script_func_global_12)` in `script.c`.
He puts his star at (0, 2048, 0); a `bhvCcStarMarker` with the same param overrides that. After his defeat he shrinks, falls
through the floor and waits for y < 1700 to walk again: in this patch (y 210) he would come back at once, tiny. Delete him or
hide him after the star instead. Dialogs 150, 152, 168, 151. He turns round at walls and roams 1200 round his home. Chomps and
Wigglers share a small pool of segments, so only one of them.

## Red coins (all eight collected in `tests/red_coins.txt`)

Shelf behind the waterfall (5330,1370,-6850); rock in the pool (4560,230,-5950); under water in the wheel's race
(4580,-260,-620); ridge of the covered bridge (700,980,2900); stepping stone (2330,160,2360); under the covered bridge
(700,-10,3150); bottom of the millpond (-4020, .., 4180); under the west bridge (-5650,-10,4281).

## Secrets

1-ups: silo dome, shelf beyond the waterfall, hollow log at (-4900, 5950), far end of the beam in area 2. Hearts: patch
(-3800, 310, 1050) and east side (3050, .., -1750). Blue coin switch (2480, 3420).

## Numbers in use

Models 0x03..0x13 (`wmh_models.h`); free: 0x14..0x16, 0x35..0x53. Dialogs 192..201 (signs); free: 202, 203.
Warp nodes, area 1: 0x0A start, 1 and 2 doors, 3 and 4 mushroom rings, 0xF0, 0xF1; area 2: 1, 2, 0xF0, 0xF1.
Objects: 215 in area 1, 44 in area 2 (limit of the design 250: 35 left in area 1; trees are 65 of them).
Triangles: area 1 29200 drawn, 10300 solid; area 2 6600 and 1300. That is over the design's 9000/5000 for area 1; the game needs
about 13 % of one processor core for it and the pool for surfaces is two thirds full. Don't add much more solid ground.

## Tests

`python3 expansion/levels/wmh/tests/make.py` writes them, `tools/harness/run.py <file>` runs them. All passed at the last commit.

| Script | Covers |
|---|---|
| `roads.txt` | every road and ramp from the start to each landmark |
| `high_places.txt` | loft, steps, head deck, hanging bridge, flume, waterfall, barn roof, silo, bridge roof, dock |
| `maze.txt` | to the heart, to the switch, back door, hollow log |
| `red_coins.txt`, `blue_coins.txt` | all reds; switch and three of the six blues |
| `warps.txt` | entrance, plateau door both ways, mushroom rings both ways |
| `windmill_inside.txt` | the whole way up, beam, gallery door both ways |
| `signs.txt` | nine signs open and close |

`windmill_inside.txt` jumps between standing gears and hoists; it has to be rewritten once they move, and `maze.txt` once the
gate is closed. The exits 0xF0 and 0xF1 lead to castle area 4, nodes 0x33 and 0x65, which don't exist in this branch: the game
crashes there until the castle is merged. Not tested here for that reason.

A `tp` in a harness script must end above the ground: below it Mario falls out of the world and dies.
`warp wmh 2 1` puts him behind the door, outside of the shaft; go through the real door instead.

## Shared change

`src/engine/surface_collision.c` (own commit): `find_floor` returns the highest floor below a point, not the first in the list.
The lists are sorted by one corner of each triangle, so a steep bank won over the dock standing above it and Mario fell through.
