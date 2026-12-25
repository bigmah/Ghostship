# Toybox Tumble (course 16, `tbt`)

A child's room at night, Mario the size of a toy. Area 1 is the room, area 2 the inside of the doll's house.
**State: finished and playable.** All six stars can be won by real input, every machine moves, foes and secrets are in (see "Tests"
for what was tried and "What is left" for what wasn't).

Everything seen is made by `expansion/levels/tbt/build.py` (`blender -b --python expansion/levels/tbt/build.py`, `-- --stats`
prints triangles per part). Never edit `levels/tbt/tbt_assets.*`, `tbt_models.h`, `tbt_skybox.c`.

| File | What |
|---|---|
| `art.py` | textures, materials |
| `toys.py` | shapes: blocks, bricks, books, crayons, balls, soldiers, teddy |
| `track.py` | path of the train and of the marbles, wooden track |
| `room.py` | area 1: shell, furniture, castle, light; all positions are constants above the function that uses them |
| `machines.py` | models and collision of everything that moves, their places, path data; the foes' own models |
| `things.py` | area 1: coins, signs, 1-ups, cannon, blue coins, red coins, stars 1 and 4, foes |
| `house.py` | area 2, all of it |
| `levels/tbt/script.c` | warps, music, terrain |
| `levels/tbt/behaviors.c`, `objects.h` | behavior scripts |
| `levels/tbt/machines.c` | the machines, one section each, with a comment on what they do |
| `levels/tbt/foes.c` | dust bunny, clockwork soldier, fish |

## Map

Room 14000 x 14000, ceiling 6200. y up, +x east, +z south; window north, door south. Heights of the walkable collision in
hundreds (0-9, then A=10 ... M=22, Z=35 and more; `.` is the floor). One character is 250 wide (x from -7000 to 7000), one line
500 deep; the number is z. Objects (train, dominoes, jack-in-the-box, top, lids) aren't in it, nor the
bricks that lead up to Jack's box at (-3978, 4903) and (-4259, 4591).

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
| Station | platform x -50..1350, z 2860..3300; the train halts so that the first wagon is before it | 224 |
| Viaduct | north part of the railway, z -4500 | 924 |
| Spinning top | dances round (2200, 0, 2200), r 220 | rim 330 |
| Balloon basket | (2500, 940, 1250), five coins; the top throws Mario there | 940 |
| Balloon | (2500, 2190, 1250), a 1-up above it at 2700 for the cannon | 2610 |
| Lantern | (0, 4700, -300), out of reach | about 5300 |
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
seat at y 114. When Mario has stood on it for half a second, the camera shows the fireplace and the panel sinks by 366. In the attic: ten
coins and three 1-ups on the trunk. The dolls' heads turn to Mario only while he looks the other way.

## Stars

Numbers as on the select screen; the star's parameter is `(number - 1) << 24`.

| # | Name | How |
|---|---|---|
| 1 | CLIMB THE BLOCK CASTLE | Lies at (-170, 2010, -430) between the pillars; the blocks are numbered 1 to 9 |
| 2 | ALL ABOARD THE TOY TRAIN | Appears at (-1500, 1135, -5850) on the window seat, with the star's own scene, when Mario stands on the train and the engine is on the bridge (1000 after the climb begins to 500 before its end). Then it stays. Jump over from a wagon. Seen by nobody who walks there |
| 3 | TOPPLE THE DOMINOES | Hit the smallest domino. The last one opens the toy chest, the star rises to (4800, 350, 5650). The fallen dominoes are the way up to the rim, 29 degrees at most |
| 4 | MARBLE RUN MADNESS | Lies at (6130, 3680, 1800) under the hopper on top of the bookshelf |
| 5 | RED COINS ON THE BOOKSHELF | Appears at (5620, 2800, -1700) after the eight red coins |
| 6 | JACK'S BIG BOUNCE | Lies on the moon of the mobile and turns with it. Jack throws Mario up to y 3700, the moon's seat is at 3204 |

**What changes with the act:** 1: a fourth guard on the castle's north wall; 1 and 2: a guard before the gate; 2 to 6: the cannon's buddy is
there; 4: five marbles instead of three; 5: six flying books instead of three. No star depends on the act; each was won in
its own act, star 5 in act 1.

## Machines (`levels/tbt/machines.c`)

Model ids are in `tbt_models.h`, `TBT_LOAD_MODELS()` is in the script. Collision data is named `tbt_<model>_collision`.

| Behavior | Parameters | What it does |
|---|---|---|
| `bhvTbtTrain` | byte 2: 0 engine, 1-3 cars; byte 1 (engine): the star | Follows `tbt_track_path` (281 points, closed, 28063 long) at 25 on the floor, 18 uphill, 16 on the bridge, 26 downhill. Whistles and halts 150 frames at the station. Cars 640 apart. Carries Mario round the curves, also when he jumps straight up (`sTrain.under`). Who stands on the rails is tossed aside, 1 damage. A car that the camera is in isn't drawn while Mario rides |
| `bhvTbtYoyo` | byte 2: number 0-2 | Hang from the bed at 8000, 9300, 10600 on the track (`tbt_yoyo_places`), 1 damage, pull up for the higher cars |
| `bhvTbtDomino` | byte 2: place, 0 the smallest | 15, 240 to 1700 high, `tbt_domino_chain` has pivot x, z, yaw, height. Number 0 falls when hit, dived or pounded, or when pushed for 12 frames; the others only rock. Each strikes a higher note of a toy piano. How far one can fall is computed from the one after it |
| `bhvTbtChestLid` | byte 1: the star | Opened by the last domino, lets the star rise |
| `bhvTbtJackBox`, `...Lid`, `...Crank`, `...Clown` | | (-3880, 0, 4250), yaw 42. After 12 frames on the lid the crank turns to "Pop goes the weasel" for 48 frames, then Mario flies: 155 upwards, twirling, steerable |
| `bhvTbtMobile` | | 0x55 a frame. Carries the star with index 5 (moon) and the 1-up above y 2500 (cloud) |
| `bhvTbtTop` | | Dances. With Mario on it, it winds up for 50 frames and throws him: 94 upwards, 16 where the stick points, or outwards |
| `bhvTbtPianoKey` | byte 2: note 0-12, byte 4: 1 for black | Sinks by 42 and plays. Scale walked from 1 to 8: five coins. 1 1 5 5 6 6 5 hopped: a 1-up at (3950, 560, 990). Once each |
| `bhvTbtMarble` | byte 2: place 0-4 | r 125, 17 a frame down `tbt_marble_path`, from wall to wall. 1 damage with a knock back. Drops into the hopper again at the top |
| `bhvTbtDoll`, `bhvTbtDollHead`, `bhvTbtFirePanel` | | see the puzzle |

Sounds are vanilla effects, except two in the shared sequence table: `SEQ_TBT_NOTE` (one toy piano note, `cc_play_note(seq, semitones)`),
`SEQ_TBT_WHISTLE`, made by `expansion/music/tbt_toys.py`. Scenes use `cc_watch()` from `include/cc_objects.h`: call it every frame with a camera
position and focus; the camera returns to Mario when the calls stop. A star's scene can't start while it runs.

## Foes

| | Where | |
|---|---|---|
| `bhvTbtSoldier` | castle: east wall and yard always, gate, north wall by act | byte 2: half of the beat in 100 units. Marches, salutes, charges, runs down. 3 coins |
| `bhvTbtDustBunny` | five under the bed | sit until Mario comes near. 1 coin |
| goombas | three on the rug (2000, -500), two single, five tiny ones before the drawers (3050, -2300) | |
| Koopa (-300, -3600), two bob-ombs in the yard, two fly guys over the bed, flying books on the shelf, a Bub in the tank | | |
| `bhvTbtFish` | five in the tank, harmless | byte 2: number. The game's own fish would leave through the glass |
| Doll's house | three boos upstairs, two haunted chairs in the kitchen | |

Hearts: (760, 100, -300) in the castle.

## Coins, lives, secrets

Area 1: 211 coins (blue and red ones counted by their worth, no foes), area 2: 46: the 100-coin star is possible in every act.
Blue coin switch on the bed (-3900, 1750); the six coins lie up the bed and can be done in time on foot.
1-ups: window sill, behind the drawers (6360, 0, -6200), over the balloon, on the mobile's cloud, the star song on the piano;
doll's house: bathroom cupboard, three in the attic. The balloon's basket has five coins.
Fading warps 0x0C under the bed (-6200, -2450) <-> 0x0D behind the clock on the drawers (4800, 2200, -5900).

## Dialogs (`src/port/text/tbt.inc.h`)

180 on entering, 181 start, 182 castle, 183 station, 184 dominoes, 185 bookshelf and marble run, 186 jack, 187 hall and
188 parlour of the doll's house, 189 "for sale" at the doll's house, 190 piano, 191 spinning top. None is free.

## Warps

Area 1: 0x0A start, 0x0B door of the doll's house, 0x0C/0x0D fading. Area 2: 0x0B door, 0x0E only for tests. 0xF0 and 0xF1 in both areas lead to
LEVEL_CASTLE area 4 (nodes 0x32, 0x64), **which doesn't exist on this branch: a star, death or exit crashes here.** To be tried after the merge.

## Tests

`tools/harness/run.py expansion/levels/tbt/tests/<name>.txt`

| Test | |
|---|---|
| `star1_block_castle` ... `star6_jack` | one per star, each ends with taking it. Star 4 is run in act 4 with all marbles, star 6 needs the turning mobile |
| `warp_dolls_house`, `warp_fading` | |
| `yoyos`, `train_bump`, `top_basket`, `piano_scale`, `marble_hit` | machines; train, dominoes, chest, Jack and mobile are in the stars' tests |
| `soldier`, `dust_bunny` | own foes |
| `blue_coins`, `cannon` | |
| `route_drawers`, `route_aquarium`, `route_dolls_house` | ways |
| `window_seat`, `behind_drawers`, `mobile_cloud`, `cannon_balloon`, `piano_song`, `fire_panel` | the 1-ups: each is really taken, only the one in the bathroom cupboard has no test |

`coursestars` counts stars, it doesn't tell which one: the `state` line shows them as bits (`courseStars=0x02` is star 2).
The jumps of the bot are timed by frames, so moving a block or board can break a test without breaking the way.

## Good to know

- The harness's `warp tbt 2 0x0B` puts Mario outside the door, into nothing. Use node 0x0E. Walking through the door is right.
- A ledge needs a front at least 130 high to be grabbed, and 160 of headroom above it, or Mario gets stuck under the next board.
- A step of more than about 30 stops a walking Mario: station and doorstep have an invisible ramp over their steps.
- Lying dominoes: only the first one has its whole back as collision, of the others the lower half is left out, because of two floors close
  together the game takes the wrong one.
- White keys have no side walls and overlap by a hair: otherwise a sunken key is a pit with walls 42 high.
- Keep things out of the way of the guards, who stop at walls and edges.
- Static triangles: area 1 24465, area 2 9110; at full speed here before the machines and foes came in, not measured since. 170 to 215 objects.

## What is left

1. Exits, death and star select after the merge: LEVEL_CASTLE area 4 doesn't exist on this branch.
2. Nobody has heard the sounds yet. They were chosen by where the original uses them; the toy piano and the whistle were only looked at as data.
3. Haunted chairs are vanilla size and look small beside the doll's furniture.
