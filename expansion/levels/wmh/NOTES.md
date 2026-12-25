# 17 Windmill Hollow (`wmh`)

A valley in October, ten minutes before sunset. This file is for whoever works on the course next: first what is there, then
how the machines, enemies and stars work. Coordinates are game units, +y up, north is -z, yaw 0 faces +z (south).

## State

Finished and tested: both areas, all machines, enemies, bosses, seven stars (six and the 100 coins), secrets, warps, cannon, signs.
What could still be better stands at the end under "Left over".

## Files

| File | Content |
|---|---|
| `plan.py` | Every coordinate the rest uses. `python3 plan.py out.png` draws the map |
| `build.py` | Materials, light, land, water; runs the next four files in its own namespace. `-- --census` lists triangles, `-- --maze` prints the maze |
| `land.py` | The ground as one height function with regions cut into it, painted roads, cast shadows |
| `things.py` | Buildings, fields, maze, orchard, waterfall, trees, woods, lamps and the light under them |
| `nooks.py` | What breaks the terrace walls: cellar, cider press, log store, oven, the round door in the hill, the spring |
| `inside.py` | Area 2 |
| `machines.py`, `moving.py` | What moves: the models (`moving.py` has the meshes) and where each thing stands, in which act, with which parameters |
| `populate.py` | Coins, signs, 1-ups, warps, poles, enemies with their acts. New objects that need no code go here (`a.obj` area 1, `b.obj` area 2) |
| `props.py`, `art.py` | Meshes and painted textures (`python3 art.py out.png` = contact sheet) |
| `tests/make.py` | Writes the harness scripts in `tests/` |
| `levels/wmh/` | `script.c`, `wmh_models.h`, `wmh_objects.h` (list of all behaviors), `behaviors.c` (their scripts), `objects.c` (machines), `critters.c` (pumpkin, crows, hay, wind, leaves), `lookout.c` (camera on the roads, trees that fade, Chuckya's limits), `garden.c` (smoke, spray, foam, light, eyes, apple trees); `wmh_assets.*` and `wmh_skybox.c` are generated |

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
| Hill | centre (0, -1300) | Terraces y 560 (r 2900), 900 (r 2360), 1240 (r 1830), 1560 (r 1320); ramps south, west, north, east, walked clockwise. Each terrace has its own wall (`RING_FACES` in `build.py`): dry stone, earth bank with creepers, palisade, whitewashed stone with ivy. Alcoves (`NOOKS` in `plan.py`: ring, degrees, width, depth): cellar and cider press below, log store on the third, oven on the fourth; round front door in the earth bank at 33 degrees; a spring runs down over all four at 88 degrees |
| Windmill | (0, 1560, -1300) | Door south (warp 1). Gallery y 2740, r 480..850, railing open at -15..45 degrees (sails) and 195..225. Nest on the cap y 3590, r 236. Sails' hub (0, 3210, -370) |
| Watermill | x 4790..6150, z -2150..-650 | Terrace ("loft") y 1150 on its west side; steps down to the head deck (4100..5000, 1200, -2760..-2360) |
| Flume | (4560,1200,-2740) to (4260,1290,-6100) | Walkable trough from the head deck to the shelf |
| Hanging bridge | (4110,1200,-2560) to (1720,1240,-1880) | Head deck to the third terrace |
| Shelf | y 1290, z -6660..-7050, x 3800..6750 | Path behind the waterfall, 1-up at its east end |
| Gun platform | (-1700, 440, 4720) | Masonry in the river bank below the south road: cannon, bob-omb buddy (acts 2-6). It has to be exactly level, or the buddy slides into the river |
| Barn | 1300 x 1700 round (5250, 2950) | Bale stack (3970, 3450), shed roof, bale on it, main roof, ridge y 1470, landing stage y 1476, z 680..2360, with rails, and a bar that is up while the balloon is away |
| Silo | (6300, 2250) | Ladder = pole on its south-east side, 1-up on the dome (y 1951) |
| Stubble field | round (2480, 3420) | Hay bales (r 165), blue coin switch, six blue coins |
| Millpond | (-3250, 3700), 1480 x 1020 | Island y 25, dock at (-3000, 4800), boat |
| Pumpkin patch | (-5150, 210, 330), half sizes 1480 x 1380 | Stone wall with gates: south (-5300, 1710), east (-3670, 330). The Wiggler's house, a pumpkin of radius 400 with door, windows, chimney and letter box, at (-4210, -590), door to the south-west. Scarecrow (-5330, -640). Big pumpkins along the edge; those in the south and west stay below 230, because the camera looks over them |
| Maze | corner (-6600, -6500), 6 x 6 cells of 580, y 190 | Corn 330 high, close camera. Cell (c, r) has its centre at (-6600+580(c+.5), -6500+580(r+.5)). Pennants, a lamp on a high post and a scarecrow stand over the corn to find one's way by; something lies in every dead end. Round the heart the walls go on invisibly up to y 1690, against wall jumps |
| Orchard | between hill and Old Stone, `ORCHARD` in `things.py` | Six apple trees to shake |
| Pool under the waterfall | (5330, -5850) | Red coin on the rock (4810, -5830): jump from under the flume, or swim round and climb |
| Hollow log | (-5560, 5930), yaw 142 | 1-up inside |
| Old Stone | (-380, 2350, -5980), r 400 | Can't be climbed: only by balloon. A jetty reaches out to where the basket stops |
| Mushroom rings | (-5200, 372, 6300) and (2450, 259, -6250) | Fading warps 3 and 4 |

Edges: cliffs and wooded steps all round. Over the rim stands a wall that only Mario feels (`edge` in `things.py`, up to y 5600,
no camera collision), so nobody gets out, not from the shelf either. The camera flies through the cliffs on purpose: seen from
behind they are invisible.

Camera: `CAMERA_MODE_RADIAL` round the windmill, about 1000 further out than Mario, so tall things belong on the side of a road
that faces the hill. Where that isn't enough `lookout.c` helps (one `bhvWmhLookout`, always active):

- Trees (`bhvTree` and the apple trees) between the camera and Mario, or right in front of the lens, fade in three steps. They need
  two more models each, half and mostly transparent (`..._A`, `..._B`), and a line in `sTrees`.
- `sShots`: boxes in which the camera stands somewhere else, one line each: roads along the patch, maze to orchard, Old Stone, pool and
  its west shore, shelf behind the waterfall, plank bridge, barn climb, farmyard, landing stage, stubble field, foot of the first ramp,
  inside the covered bridge (`AXIS`: camera south of Mario, under the roof), the mill's door. Neighbouring boxes should touch and look
  about the same way, otherwise the camera swings out and in. C-left and C-right turn a shot, C-down takes it further away.
- `look_round()`: when something solid hides Mario now or in 11 frames (`look_ahead()`, stops at walls), the camera takes the nearest free
  view from `sPeeks` and comes back 24 frames after the first one is free. Works in shots, in the valley's camera and while swimming, not
  in the close camera (maze) and not in Mario's own (R). It sees solid surfaces; `SURFACE_NO_CAM_COLLISION` doesn't count, except 77:
  give `put(..., big=True)` to props that can hide Mario (bales, silo, carts, giants). Plants have no collision: it doesn't see them,
  so `cluster()` keeps bushes out of the line from the roads to the camera.
- A second `bhvWmhLookout` with parameter 1 stands in area 2 (`SHAFT`): on stairs, landings and gallery the camera looks in from outside,
  a little behind Mario. Things on the landings stand at the inner edge for that reason.
- When Mario drops in from the castle the first picture shows the whole valley with the mill; any input ends it.
- The water wheel has a shot of its own in `objects.c`: down on the race while Mario swims, further away while he rides.

`tests/sight.py` measures it without pictures: from every standing place of a grid, or along any script with `trace 5`, is Mario hidden?
Grid of 881 places: 128 hidden before this camera, 59 now, nearly all of them in the corn, in a bush or inside a house. Along the
roads both ways and the high places: 12 of 1251 samples, never longer than half a second.

Shadows on the ground are painted by `Shadows` in `land.py`: one layer, darkened once however many things overlap, with a soft rim.

Edges of painted places (field, yard, junctions) are listed in `RIMS` in `build.py`: `Land.rim()` lays a ragged band over them.

Maze: in from the south at cell (5,5), out by the back door in the east at (5,0). Way to the heart (the four middle cells): (5,5)
(5,4) (5,3) (4,3) (4,2) (4,1) (3,1) (3,0) (2,0) (2,1) (1,1) (1,0) (0,0) (0,1) (0,2) (1,2) gate (2,2). Way to the switch: from
(1,2) on to (1,3) (0,3) (0,4) (1,4) (2,4) (2,5) (1,5) (0,5). The gate is the only way into the heart.

## Area 2, inside the windmill (shaft of radius 1400 round (0, 0), floor y 0)

Angles: 0 = south (+z), 90 = east. The camera (radial round the axle) looks in through the wall: walls are drawn from inside only
and don't stop it. What it would see outside is covered by a dim jacket of planks at radius 2700. The crawl space under the stairs
(38..62 degrees) is boarded up. Way up (`star1_gallery.txt`), or from act 2 on by the lift at 240 degrees, r 860, from the floor to landing 3:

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
| 2480..2800, 2640..2960 | hoist 0 and hoist 1, pallets 340 wide | (-807, 608) and (-401, 861) |
| 2960 | gallery, r 760..1370, door 2 in the east | -4..136 degrees |
| 2910 | cross beam to a 1-up | from 45 degrees (gap in the railing 35..54) to 225, r 1180. A round platform (r 250, y 2918) lets one pass the axle |

A fall from the top costs energy but never the life with full power. The gears mesh: `mid`/`great` and `great`/`pinion` touch, so
neighbours have to turn in opposite directions, speeds as 1/radius.

## Machines

All constants (speed, places, times) stand at the top of each machine in `objects.c` and `critters.c`. Placement: `machines.py`.
A platform publishes its speed with `wmh_place()`, otherwise Mario slides off. `cc_camera_hold()` (shared, see
`expansion/README.md`) holds a shot; every machine that needs one asks for it itself.

| Behavior [2nd parameter byte] | What it does |
|---|---|
| `bhvWmhSails`, `bhvWmhSailBoard` [arm 0-3] | Hub (0, 3210, -370), 30 s a turn, east side rises. Boards 500 x 280 hang level, 240 below their pins: arms 0 and 2 far out (r 1060), 1 and 3 near (r 500). The first landing on a board rings its bell (kept in the respawn info, so also after a visit inside). Shot from the south while Mario rides, and from the east while he is on the cap (the valley's camera would look through the turning sails) |
| `bhvWmhBellStar` | After the fourth bell star 2 appears in the nest, with the usual cutscene |
| `bhvWmhWheel`, `bhvWmhWheelBoard` [0-7] | The current ends at `RACE_STILL`, where the boards come up: whoever only drifts is lifted too. Centre (4565, 510, -1400), 23 s a turn, south side rises. Boards are solid from above only: they lift whoever swims in the race. Step off east at the loft (y 1150) |
| `bhvWmhBalloon` (`bhvWmhPart`: door, pilot, flame) | Waits at (5250, 1476, 1520). 14 frames after Mario has stepped in the door closes, 20 s of flight past the wheel and the falls to (-8, 2350, -5484). Waits there; brings him back when he steps in again; comes back alone when he is gone or has jumped off. A stamp on the floor (ground pound) or a blow against the burner lifts it 250 for a while: four of the eleven coins on its way hang that high. Who jumps in the basket is carried along (`keep_aboard`). Pilot: a top hat; he hops when the burner roars. `balloon_at()` stands in `objects.c` and again in `machines.py`, change both |
| `bhvWmhStageGate` | Bar at the edge of the landing stage: goes down 178 when the balloon is there with its door open |
| `bhvWmhAppleTree` [1-3 coins, 4 goomba] | A blow against the trunk or a ground pound within 420 shakes three apples down; the first time what is in the parameter too. An apple gives back one piece of power |
| `bhvWmhSmoke` [0 chimney, 1 spray], `bhvWmhFoam` [0-2], `bhvWmhGlow`, `bhvWmhEyes` | Smoke; spray and rings at the foot of the waterfall; light round the lamps; eyes in the dark of the Wiggler's door, they blink and hide when Mario comes near |
| `bhvWmhMazeGate` | Shut at (-5440, 190, -5050). Purple switch in cell (0,5): shot of the gate, 400 frames open, ticking. Stays open once Mario is in the heart. The same object holds the camera at the maze's entrance, where the valley's camera would stand in the corn |
| `bhvWmhGear` [0-4] | mid, great, pinion, runner stone, brake wheel. Speeds as 1/teeth, neighbours against each other; the brake wheel in step with the sails |
| `bhvWmhHoist` [0-1] | 320 up and down, 62 frames under way, 34 at rest, opposite to each other |
| `bhvWmhLift` | Acts 2-6. Goes up 14 frames after Mario has stepped on, comes down when he has left, stops above his head |
| `bhvWmhHayBale` [reach / 50] | (2560, 4100) and (1480, -5700). Pushed from the side; on top it rolls to where Mario stands |
| `bhvWmhBaleCart` | Acts 2-6, (1600, 5520). A bale down the yard road every 110 frames while Mario is near; two points of damage, 160 high: a jump clears it |
| `bhvWmhWind` [radius / 50] | Old Stone (to the east) and hanging bridge (to the south). 95 frames calm, 28 leaves and howling, 80 push: running against it is enough, standing still is not |
| `bhvWmhCrow` [coins] | Six of them; fly off when Mario comes near, the first time some drop coins (scarecrow in the patch 5, barn 3, near the cannon 2) |
| `bhvWmhPumpkin` [0-2] | See star 5 |
| `bhvWmhLeafFall` | A leaf now and then, only as long as fewer than 480 objects are active |

Cannon: lid at (-1700, 438, 4720). Parameter 0x07 in the second byte: it looks east to the barn (yaw 99.8) and turns 90 degrees either
way, so the mill is in reach and the heart of the maze is not. Shot without aiming it lands in the farmyard; 20 frames to the left with the height it starts with reach the gallery. In act 1 nobody is there
to open it, but a lid once opened in a later act stays open, as in every course of the game. A good shot reaches the gallery and
star 1 without going through the mill: left in on purpose, it takes a cannon opened in act 2 or later. It is not hard, see above.

Chuckya carries Mario without regard to walls and would drop him inside a cliff or out of the world. `keep_chuckya()` keeps him in
x -1500..2300, z -6550..-4300, 3260 away from the mill's axis and 860 from the Old Stone.

## Acts

| | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---|---|---|---|---|---|
| Cannon, lift, rolling bales | | x | x | x | x | x |
| Wiggler's house (-4210, 210, -590) | munches | munches | munches | munches | bursts, Wiggler | empty shell with coins |
| Monty moles in the patch | x | x | x | x, two | | x, two |
| Heave-ho in the yard of the watermill | | x | x | | | x |
| Chuckya under the Old Stone | | | x | | | x |
| More goombas, bob-omb, koopa, fly guy | | x | | x | | x |

All stars but 5 can be had in every act; so can the 100 coins: about 260 (acts 1 and 5) to 281 are there.

## Stars

Param = index << 24. Names and promises are in `src/port/text/wmh.inc.h`.

| Index | Star | Place | How |
|---|---|---|---|
| 0 | TO THE TOP OF THE WINDMILL | (-690, 2990, -1300), gallery west | Up through area 2, out of door 2, round the gallery |
| 1 | LEAP FROM SAIL TO SAIL | (0, 3950, -1300), nest | Ring the four bells: gallery, arm 1, arm 0, arm 3 over the top, arm 2, then up and over to the nest. Sign 203 tells it |
| 2 | LOST IN THE CORN MAZE | (-4860, 450, -4760), heart | Switch in cell (0,5), back to the gate in 13 s; a straight run takes about 5 |
| 3 | RED COINS OF MILL RIVER | (-3250, 330, 3700), island | `bhvHiddenRedCoinStar` |
| 4 | TROUBLE IN THE PUMPKIN PATCH | (-5150, 520, 330) | Act 5, see below |
| 5 | BALLOON OVER THE HOLLOW | (-380, 2620, -5980) | From the barn's ridge by balloon, against the gusts |
| 6 | 100 coins | where Mario stands | |

Wiggler: as soon as Mario is on the ground in the patch the pumpkin shakes (62 frames, time stands still) and bursts;
`bhvWmhPumpkin` spawns `bhvWigglerHead`, walks him out, lets him speak dialog 202 and sets his home to the middle of the patch.
Three hits. After each of them the pumpkin speaks for him (`lodger_hurt()`): dialog 199 is our own, 168 and 152 are the original's; his own
code would say 151, about a flooded cave, and put the camera into the wall. `hurt_camera()` stands on the side towards the middle. `talk_camera()` shows both while he talks, `arena_camera()` the whole patch
during the fight. His star goes to the `bhvCcStarMarker`. At this height he would fall
through the floor and come back at once, so the pumpkin deletes him and his body in a puff after the star. Chomps and Wigglers
share a small pool of segments, so only one of them.

## Red coins (all eight collected in `tests/star4_red_coins.txt`)

Shelf behind the waterfall (5330,1370,-6850); rock in the pool (4810,230,-5830); under water in the wheel's race
(4580,-260,-620); ridge of the covered bridge (700,980,2900); stepping stone (2330,160,2360); under the covered bridge
(700,-10,3150); bottom of the millpond (-4020, .., 4180); under the west bridge (-5650,-10,4281).

## Secrets

1-ups: silo dome, shelf beyond the waterfall, hollow log at (-5560, 5930), far end of the beam in area 2. Hearts: patch
(-3800, 310, 1050) and east side (3050, .., -1750). Blue coin switch (2480, 3420). Coins of the crows, coins in the sky (the high ones only
with the burner), coins and an ambush in the apple trees.

## Numbers in use

Models 0x03..0x16 and 0x35..0x50 (`wmh_models.h`); free: 0x51..0x53. Dialogs: 192..198, 200, 201 signs (198 stands at the landing stage and under the
Old Stone), 199 and 202 Wiggler, 203 sign on the gallery; none free. Warp nodes, area 1: 0x0A start, 1 and 2 doors, 3 and 4 mushroom rings, 0xF0, 0xF1; area 2: 1, 2, 0xF0, 0xF1.
Objects: 359 placed in area 1 for all acts together (65 trees, 157 coins, 36 lights), 50 in area 2; at most 1024 can be active.
Triangles: area 1 48900 drawn, 11400 solid; area 2 7500 and 1600. That is over the design's 9000/5000 and 250 objects for area 1;
with fast forward the game still runs 6000 frames in 6 s, at normal speed it needs about an eighth of one processor core.

## Tests

`python3 expansion/levels/wmh/tests/make.py` writes them, `tools/harness/run.py <file>` runs them. All passed at the last commit.

| Script | Covers |
|---|---|
| `star1_gallery` .. `star6_balloon`, `star7_100_coins` | each star, collected by real input, `coursestars` 0 before and 1 after |
| `wheel`, `lift`, `balloon_back`, `maze_gate`, `hay`, `wind`, `crow`, `cannon` | each machine used and proved; the way back of the balloon, the gate that shuts again |
| `balloon_play` | burner by stamp and by blow, all eleven coins, nobody walks off the stage while the balloon is away, the bar goes down again |
| `cannon_maze` | six shots at the end of its turn towards the maze, none lands in it |
| `chuckya` | lets himself be lured to six places along the cliff; Mario always comes down on solid ground |
| `orchard` | a blow, a stamp, coins, goomba, apples |
| `inside` | in by the gallery's door, beam, hidden 1-up, out again, sign 201 |
| `roads`, `roads_back`, `high_places`, `maze` | every road and ramp, the same the other way round, the ways above them, back door and hollow log |
| `pass1` .. `pass6` | one complete pass per act: from where Mario lands to the star, stick and buttons only, no teleport. `pass4` takes all eight red coins in one trip |
| `blue_coins`, `signs`, `warps` | switch and all six; ten signs; entrance, plateau door, mushroom rings both ways |

The exits 0xF0 and 0xF1 lead to castle area 4, nodes 0x33 and 0x65, which don't exist in this branch: the game crashes there
(exit code 139, `init_mario_after_warp`) until the castle is merged. The star tests therefore stop when the star is collected, and
a Mario who dies in a test shows up as that crash. `star5_wiggler` depends on the Wiggler's exact path: a changed patch needs new
distances in `make.py`; in `pass5` it is the `wait 16` before the fight. `star2_sails` jumps at fixed frames: 25 frames more on one board and it misses the nest.

After a visit to another area the harness counts objects of one kind from the other end: `WmhSailBoard:2` becomes `:1`, see `pass2`.
In water use `swim`: `goto` and `aim` steer relative to the camera, and the camera moves.

A `tp` in a harness script must end above the ground: below it Mario falls out of the world and dies.
`warp wmh 2 1` puts him behind the door, outside of the shaft; go through the real door instead.

A random player (jumps, wall kicks, long jumps, dives from about 5000 different places in area 1, acts 1-6, and 2000 in area 2, acts 3 and 6)
found no crash, no way out of the world and no place to get stuck. The one crash of the review didn't come back; every crash seen since was
the missing castle.

Round 3 of the review: masonry fills the wedges under the bridges in which the bank rises to less than 160 below the deck (Mario stuck to
nothing there). A new bridge needs the same, see the note above `covered_bridge()` in `props.py`.

## Decided against

- A sawn trunk as a bridge in the orchard: there is no brook there. The trees, windfalls, baskets and a ladder stand alone.
- Hanging grass on the palisade of the third terrace: the pointed logs stand up over its edge instead.

## Left over

- Exits, course select and what the castle says were not tested here, see above.
- The camera of the maze is close to Mario for a moment at the first corner after the entrance.
- Bushes and corn can still hide Mario when he walks off the roads into them.
- The camera may cut through a beam of the flume or the roof of the covered bridge for a few frames on its way to a new place.
- 48900 triangles are five times the design's number.
- Heave-ho, koopas, fly guys and swoops are the original's and were only watched, not fought in a test.

## Shared changes (own commits)

- `src/engine/surface_collision.c`: `find_floor` returns the highest floor below a point, not the first in the list. The lists are
  sorted by one corner of each triangle, so a steep bank won over the dock standing above it and Mario fell through.
- `src/game/camera.c`, `include/cc_objects.h`: `cc_camera_hold()`, a shot held by an object.
- `src/port/Harness.cpp`: `until`/`expect` on objects (`WmhLift:0:y`), `aimobj`, `swim <x> <z> [y]`.
- `expansion/kit/`: material layer `transparent_late`, drawn after the decals. For water in front of things with shadows or glow on them:
  before, those were drawn over the water as pale cut-outs.
