# Toybox Tumble (course 16, `tbt`)

A child's room at night, Mario the size of a toy. Area 1 is the room, area 2 the inside of the doll's house.
**State: the world is finished and walkable, nothing moves yet.** All machines stand in their places as solid objects with
placeholder behaviors; stars 1-4 and 6 and all enemies are still missing (see "What is left").

Everything seen is made by `expansion/levels/tbt/build.py` (`blender -b --python expansion/levels/tbt/build.py`, `-- --stats`
prints triangles per part). Never edit `levels/tbt/tbt_assets.*`, `tbt_models.h`, `tbt_skybox.c`.

| File | What |
|---|---|
| `art.py` | textures, materials |
| `toys.py` | shapes: blocks, bricks, books, crayons, balls, soldiers, teddy |
| `track.py` | path of the train and of the marbles, wooden track |
| `room.py` | area 1: shell, furniture, castle, light; all positions are constants above the function that uses them |
| `machines.py` | models and collision of everything that will move, their places, path data |
| `things.py` | area 1: coins, signs, 1-ups, cannon, blue coins, red coins |
| `house.py` | area 2, all of it |
| `levels/tbt/script.c` | warps, music, terrain |
| `levels/tbt/behaviors.c`, `objects.c`, `objects.h` | behavior scripts, their functions |

## Map

Room 14000 x 14000, ceiling 6200. y up, +x east, +z south; window north, door south. Heights of the walkable collision in
hundreds (0-9, then A=10 ... M=22, Z=35 and more; `.` is the floor). One character is 250 wide (x from -7000 to 7000), one line
500 deep; the number is z. Objects (train, dominoes, jack-in-the-box, top, lids) aren't in it.

```
 -6750 ..............HHHHHHHHHHHH..............................  window sill
 -6250 ...............CCCEEAAAAA........22222222A.MMMMMUMMMM...
 -5750 ...............AAAAAAAAAA........22228222A.MMMMMMMMMM...  window seat, aquarium, chest of drawers
 -5250 ...............AAAAAAAAAA........222122222.LLLLLLLML....
 -4750 ..CCCCC...............................2222.HHHHHHHNH....
 -4250 ..MQQQC....3456...............8776.....4...9B99999O9....  night table, viaduct (z -4500), drawers pulled out
 -3750 ..CCCCC..122.......122.......22115442......5555555P5....
 -3250 ...................3221.......29A61322............P.....  tent, rings, drawers' bricks
 -2750 ..GIJJJJJJJJJHG................11....1...588...BBIZZZZ..  head of the bed; ball
 -2250 ..IJKYYSKKKKKJG.............................55.FFIZZZZ..
 -1750 ..GHIMMHGGGGGFF.......ABABBAAABBFF.............2CIZZZZ..  rug, castle north wall; bookshelf from here
 -1250 ..IKKLKJIHGGGGF.......58....DD..55.............2AIZZZZ..
  -750 ..KLMMLKIIHHHGF553....55..PZZF..55..........2332AAZZZZ..
  -250 ..LMNNLKIIHHHGFEE7........ZZZZ..55...........332HHZZZZ..
   250 ..MNNNMLKIHGGGFCC6....55....Z...55.............2AIZZZZ..  castle yard, cannon; piano
   750 ..MNOONNLKIHGGF994....AA55799855AA.......2222662BKZZZZ..
  1250 ..KMNNNMLKIHGGF773.........................22662AKZZZZZ.  castle gate
  1750 ..IJKLLKJIHGGFF442.........................22882NNZZZZZ.
  2250 ..GHHIIHHGGGGFM121..................PO..............Z...  foot of the bed; spinning top not shown (object)
  2750 .............................222.....2......44..QPPPY...
  3250 ...2........................22222...2.........RR...OX...  railway, station
  3750 .......44.....................................SS...VW...
  4250 .HJMORPMKH1............233...22...............11TUUV2...  doll's house from here; tray of the marble run
  4750 .HJMORPMKH1......................................2233...
  5250 .HJMORPMKHA..............................811131111177...  START at x -2600; toy chest
  5750 .HJMORPMKHA..............................811111111141...
  6250 .HJMORPMKH................4473.......4...815111114111...
  6750 ........................................................  door
```

| Place | Where | Heights |
|---|---|---|
| Start (node 0x0A) | (-2600, 900, 5650), faces the castle, moon in the window behind it | |
| Rug, block castle | centre (0, -300), rug r 2500 | walls 514, keep 1514, tower top 1964 |
| Cannon | (750, 354, 440) in the castle yard, buddy (620, 14, 0) | |
| Bed | x -7000..-3300, z -2900..2300 | quilt 1550, hill 2350; quilt ramp from the floor at (-2950, 2500) going north |
| Under the bed | clearance 900, fading warp (-6200, 0, -2450) | |
| Window seat | x -3200..-700, z -6600..-5200 | 1000; cushions 1230 and 1450; sill 1700 |
| Aquarium | x 1400..3400, z -6500..-5300 | rim 1050, water 950, brick steps at (3000, -4940): 180, 360, 720 |
| Chest of drawers | x 3700..6100, front z -3700 to -5400 | drawers 510, 910, 1310, 1710, 2110, top 2200; ball of socks (+200) in each |
| Ruler | (5560, 2202, -5420) to (5560, 2594, -2850) | drawers' top to the third board |
| Bookshelf | x 4700..7000, z -2900..2100 | boards 150, 950, 1750, 2550, top 3500 |
| Piano | x 3700..4660, z 330..2030 | keys 340, top 650, book on it 800 |
| Tall pencil | (4450, 345, -500), a pole up to 1810 | next to the red book over the gap of the second board (1710) |
| Marble run | axis (5450, 3500), r 680; tray (3500, 4180) | 0 to 3500, ends on top of the bookshelf at (6130, 2160) |
| Toy chest | x 3300..6300, z 4900..6500 | rim 800, inside floor 60, steps to get out in the east |
| Doll's house | x -6500..-4700, z 4300..6500, door (-4660, 60, 5400) | eaves 1750 |
| Station | platform x -50..1350, z 2860..3250 | 224 |
| Viaduct | north part of the railway, z -4500 | 924 |
| Balloon basket | (2200, 940, 2200) over the spinning top | 940 |
| Lantern | (0, 4700, -300), only by cannon | about 5300, 1-up |
| Mobile | hoop (-4750, 3900, 3500) r 800, moon at (-4236, 3204, 4113) | seat of the moon 3204 |

Ways to walk (all tried, see tests): floor -> castle by the painted numbers 1 to 9; floor -> quilt ramp -> bed; floor -> bricks ->
drawers, zigzag from sock ball to sock ball -> ruler -> third board; floor -> piano -> book -> first board -> pile north ->
second board -> red book over the gap -> pile south -> third board; tray -> marble run -> top of the bookshelf; brick steps ->
aquarium.

## Area 2, the doll's house

x within 2050, z within 1400, floors at 0, 800, 1600. Everything there is dimmed by vertex colour (0.62, 0.55, 0.74) and has one
lamp per room. Hall in the middle with the front door (0, 0, 1380) and the stairs; ground floor: kitchen west, parlour east;
upper floor: bathroom west, bedroom east. The eye in the bedroom window is the teddy's button eye. The attic is only reached by
the hidden stair behind the parlour's fireplace (z -1900..-1500, from (1200, 0) up to (-1000, 1600)); the back of the fireplace is the object
`bhvTbtFirePanel`. From the attic a hatch (1200..1600, 700..1100) drops back into the bedroom.

**Puzzle** (sign 188): three dolls sit at the tea table (1380, 420); the fourth chair, yellow, stands empty at (860, 420),
seat at y 120. When Mario stands on it, the fire panel should sink by 360. In the attic: ten coins and three 1-ups on the trunk.

## Stars

Numbers as on the select screen; the star's parameter is `(number - 1) << 24`.

| # | Name | Place | State |
|---|---|---|---|
| 1 | CLIMB THE BLOCK CASTLE | (-170, 1980, -430) between the pillars | **star missing**, way tested |
| 2 | ALL ABOARD THE TOY TRAIN | window seat, e.g. (-1900, 1150, -5900) | **missing**, needs the train |
| 3 | TOPPLE THE DOMINOES | in the toy chest (4800, 350, 5650) | **missing**, needs the dominoes |
| 4 | MARBLE RUN MADNESS | top of the bookshelf (6130, 3650, 1800) | **star missing**, way tested without marbles |
| 5 | RED COINS ON THE BOOKSHELF | appears at (5620, 2800, -1700) | **works**, tested |
| 6 | JACK'S BIG BOUNCE | on the moon (-4236, 3350, 4113) | **missing**, needs the box and a turning mobile |

Star 2 must not simply lie there. The viaduct can be reached with a long jump from the bed and the cannon reaches nearly
everything, so walls don't make it a passengers' star. Let it appear (with the usual camera and jingle) when Mario stands on the
train while the engine passes the middle of the viaduct, and stay. Sign 183 already says "Stars are handed out to passengers only."

## Machines to build

Model ids are in `tbt_models.h`, `TBT_LOAD_MODELS()` is in the script. Collision data is named `tbt_<model>_collision`.
The numbers for speed and timing are my plan, not tried.

| Behavior | Parameters | Plan |
|---|---|---|
| `bhvTbtTrain` | byte 2: 0 engine, 1-3 wagons | Follows `tbt_track_path` (281 points about 100 apart, closed, clockwise from above; total 28063). Wagons 640 behind each other. 22 to 24 units a frame, about 40 s a round. Floor of a wagon 200 above the rails. The origin is on the rails. Slopes of 17 degrees up to the viaduct. In curves turn Mario with the wagon (`apply_platform_displacement` does it when oAngleVelYaw and oVel are set). Now standing at distance 27000. The track also runs under the bed (clearance 900) |
| `bhvTbtDomino` | byte 2: place, 0 is the smallest | 15, from 260 to 1450 high, `tbt_domino_chain` has pivot x, z, yaw, height. Model 1000 high, scaled, origin at the lower **front** edge, falls towards its yaw. Number 0 at (-1759, 5700) starts when hit, each one knocks the next over, number 14 at (2091, 5700) comes to rest on the rim of the toy chest, 33.5 degrees above the floor: that is the ramp up to the star. Rising clatter; all stay down |
| `bhvTbtChestLid` | | origin at the hinge (4800, 800, 6500). Opened by the last domino |
| `bhvTbtJackBox`, `...Lid`, `...Crank` | | box 600 x 600 x 540 at (-3880, 0, 4250), yaw 42; lid's origin at the hinge; crank turns about its x axis. Clown (`MODEL_TBT_JACK_CLOWN`, 890 high) isn't placed: spawn it. Lid flips when Mario stands on it for about a second. The moon's seat is 2660 above the lid and 380 away |
| `bhvTbtTop` | | (2200, 0, 2200), rim at 330. Spins, throws Mario up to the basket at 940 |
| `bhvTbtPianoKey` | byte 2: note 0-12, byte 4: 1 for black | from low C in the south to high C; sinks by up to 50, plays its note |
| `bhvTbtMarble` | byte 2: number | r 125. Rolls down `tbt_marble_path` (74 points, from the shelf to the tray). Three are placed now; Mario needs room to jump over them, the chute is 420 wide with sides of 90 |
| `bhvTbtMobile` | | turns slowly about its string; hoop, moon, star, cloud and planet are one model |
| `bhvTbtDoll`, `bhvTbtDollHead` | | heads turn to Mario when he isn't looking (sign 187) |
| `bhvTbtFirePanel` | | see the puzzle |

Places for enemies: goombas on the rug and round the station, bob-ombs in the castle yard, a mad piano or boos in the doll's house,
fly guys over the bed, something small and round-eyed under the bed (two painted eyes already look out there). A heart
is at (760, 100, -300) in the castle.

## Coins, lives, secrets

Area 1: 206 coins (25 single, 19 lines, 5 rings, 6 blue, 8 red), area 2: 46. No enemies counted.
Blue coin switch on the bed (-3900, 1750); the six coins lie up the bed and can be done in time on foot.
1-ups: window sill, behind the drawers (6360, 0, -6200), on the lantern; doll's house: bathroom cupboard, three in the attic.
Fading warps 0x0C under the bed (-6200, -2450) <-> 0x0D behind the clock on the drawers (4800, 2200, -5900).

## Dialogs (`src/port/text/tbt.inc.h`)

180 on entering, 181 start, 182 castle, 183 station, 184 dominoes, 185 bookshelf and marble run, 186 jack, 187 hall and
188 parlour of the doll's house, 189 "for sale" at the doll's house. **190 and 191 are free.**

## Warps

Area 1: 0x0A start, 0x0B door of the doll's house, 0x0C/0x0D fading. Area 2: 0x0B door, 0x0E only for tests. 0xF0 and 0xF1 in both areas lead to
LEVEL_CASTLE area 4 (nodes 0x32, 0x64), **which doesn't exist on this branch: a star, death or exit crashes here.** To be tried after the merge.

## Tests

`tools/harness/run.py expansion/levels/tbt/tests/<name>.txt`

| Test | |
|---|---|
| `star5_red_coins` | all eight coins and the star |
| `star1_castle_route`, `star4_marble_run` | the way, without the star |
| `route_drawers`, `route_aquarium`, `route_dolls_house`, `window_seat` | |
| `warp_dolls_house`, `warp_fading` | |
| `blue_coins`, `cannon` | |

The jumps of the bot are timed by frames, so moving a block or board can break a test without breaking the way.

## Good to know

- The harness's `warp tbt 2 0x0B` puts Mario outside the door, into nothing. Use node 0x0E. Walking through the door is right.
- A ledge needs a front at least 130 high to be grabbed, and 160 of headroom above it, or Mario gets stuck under the next board.
- A step of more than about 30 stops a walking Mario: station and doorstep have an invisible ramp over their steps.
- The spinning top's basket, the train, the marbles and the dominoes stand still, so the drawn world is finished without them.
- Static triangles: area 1 24401, area 2 9110; at full speed here.

## What is left

1. The machines above, stars 1-4 and 6 with a test each.
2. Enemies.
3. Exits, death and star select after the merge.
4. Balance: 100 coins in every act, times of the train.
