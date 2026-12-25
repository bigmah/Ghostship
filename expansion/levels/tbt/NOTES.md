# Toybox Tumble (course 16, `tbt`)

A child's room at night, Mario the size of a toy. Area 1 is the room, area 2 the inside of the doll's house.
**State: finished and playable, two rounds of critics worked in** (see "After the critics"). All six stars can be won by real input,
every machine moves, foes and secrets are in (see "Tests" for what was tried and "What is left" for what wasn't).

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
 -3750 ..CCCDC..122.......122.......22115442......5555555P5....
 -3250 ...................3221.......2RSO1322............P.....  tent, rings, drawers' bricks
 -2750 ..GIMNOMJJJJJHG................11....1...588...DBIZZZZ..  head of the bed; ball
 -2250 ..IJNYYUMKKKKJG.............................55.FFIZZZZ..
 -1750 ..GHIMMMGGGGGFF.......ABABBAAABBFF.............2CIZZZZ..  rug, castle north wall; bookshelf from here
 -1250 ..IKKLKJIHGGGGF.......58....DD..55.............2AIZZZZ..
  -750 ..KLMMLKIIHHHGF553....55..PZZF..55..........2332AAZZZZ..
  -250 ..LMNNLKIIHHHGFEE7........ZZZZ..55...........332HHZZZZ..
   250 ..MNNNMLKIHGGGFCC5....55....Z...55.............2AIZZZZ..  castle yard, cannon; piano
   750 ..MNOONNLKIHGGF994....AA55799855AA.......222266CAKZZZZ..
  1250 ..KMNNNMLKIHGGF773...................PP....22662AKZZZZZ.  castle gate
  1750 ..IJKLLKJIHGGFF442.........................22882NNZZZZZ.
  2250 ..GHHIIHHGGGGFM121..................................Z...  foot of the bed; spinning top not shown (object)
  2750 .............................222.....2......44..QPPPY...
  3250 ...2........................22222...2.........RR...OX...  railway, station
  3750 .......44.....................................SS...VW...
  4250 ..JMORPMKH1............233...22...............11TUUV....  doll's house from here; tray of the marble run
  4750 ..JMORPMKH3.2....................................2233...
  5250 ..JMORPMKHA..............................811131111177...  START at x -2600; toy chest
  5750 ..JMORPMKHA..............................811111111141...
  6250 ..JMORPMKH................4473.......4...815111114111...
  6750 ........................................................  door
```

| Place | Where | Heights |
|---|---|---|
| Start (node 0x0A) | (-2600, 2200, 5650): Mario falls into the picture while the camera sinks behind him (`bhvTbtArrival`). Castle, quilt and moon in the window | |
| Door | ajar, leaf from x -3650 to -2110, lit hall behind it (invisible wall). Five coins in the wedge of light from (-1150, 0, 6060) on | |
| Rug, block castle | centre (0, -300), rug r 2500 | walls 514, keep 1514, tower top 1964 |
| Cannon | (750, 354, 440) in the castle yard, buddy (620, 14, 0) | |
| Bed | x -7000..-3300, z -2900..2300 | quilt 1550, hill 2350; quilt ramp from the floor at (-2950, 2500) going north |
| Under the bed | clearance 900, fading warp (-6200, 0, -2450) | |
| Window seat | x -3200..-700, z -6600..-5200 | 1000; cushions 1230 and 1450; sill 1700 |
| Aquarium | x 1400..3400, z -6500..-5300 | rim 1050, water 950, brick steps at (3000, -4940): 180, 360, 720 |
| Chest of drawers | x 3700..6100, front z -3700 to -5400 | drawers 510, 910, 1310, 1710, 2110, top 2200; ball of socks (+200) in each |
| Ruler | (5560, 2202, -5420) to (5560, 2594, -2850) | drawers' top to the third board |
| Bookshelf | x 4700..7000, z -2900..2100. The rows of books are closed boxes, nobody gets in or on top | boards 150, 950, 1750, 2550, top 3500 |
| Top of the bookshelf | snow globe (6190, -2480), paper plane (5980, -1700), ring of coins (6000, -450), leaning pictures, cobweb, two dust bunnies (6330, -300) and (5850, 520), star 4 in the south | 3500 |
| Night table | x -6600..-5230, z -5020..-3480: lamp, milk, cookies, a ring of eight coins round the lamp | 1200 |
| Piano | x 3700..4660, z 330..2030. Mario stands west of it, so key 1 is in the north (z 420..610) and key 8 in the south (z 1750..1940) | keys 340, top 650, book on it 800 |
| Tall pencil | (4450, 345, -500), a pole up to 1810 | next to the red book over the gap of the second board (1710) |
| Marble run | axis (5450, 3500), r 680; tray (3500, 4180) | 0 to 3500, ends on top of the bookshelf at (6130, 2160) |
| Toy chest | x 3300..6300, z 4900..6500 | rim 800, inside floor 60, steps to get out in the east |
| Doll's house | x -6500..-4700, z 4300..6500, door (-4660, 60, 5400) | eaves 1750 |
| Gutter | on the wall's side of the doll's roof, x -6600..-6440, z 4150..6600; drainpipe (-6430, 4060) is a pole up to it. Five coins, a 1-up at (-6520, 6300). Who falls on that side of the roof slides into it | 1868 |
| Station | platform x -50..1350, z 2860..3300; the train halts so that the first wagon is before it | 224 |
| Viaduct | north part of the railway, z -4500 | 924 |
| Spinning top | dances round (2200, 0, 2200), r 220 | rim 330 |
| Balloon basket | (2500, 940, 1250), five coins; the top throws Mario there | 940 |
| Balloon | (2500, 2190, 1250), carries the basket | 2610 |
| Yellow balloon | tied to the stacking rings, a 1-up on it at (1050, 2910, -3250) for the cannon, coins along the flight | 2870 |
| Lantern | (0, 4700, -300), out of reach | about 5300 |
| Mobile | hoop (-4750, 3900, 3500) r 800, moon at (-4236, 3204, 4113) | seat of the moon 3204 |

Ways to walk (all tried, see tests): floor -> castle by the painted numbers 1 to 9; floor -> quilt ramp -> bed; floor -> bricks ->
drawers, zigzag from sock ball to sock ball -> ruler -> third board; top of the bookshelf -> paper plane -> bed; floor -> piano -> book -> first board -> pile north ->
second board -> red book over the gap -> pile south -> third board; tray -> marble run -> top of the bookshelf; brick steps ->
aquarium.

## Area 2, the doll's house

x within 2050, z within 1400, floors at 0, 800, 1600. Everything there is dimmed by vertex colour (0.62, 0.55, 0.74) and has one
lamp per room. Hall in the middle with the front door (0, 0, 1380) and the stairs; ground floor: kitchen west, parlour east;
upper floor: bathroom west, bedroom east. The eye in the bedroom window is the teddy's button eye. The attic is only reached by
the hidden stair behind the parlour's fireplace (z -1900..-1500, from (1200, 0) up to (-1000, 1600), 36 degrees with
`SURFACE_NOT_SLIPPERY`: on an ordinary floor Mario crawls up at a quarter of his speed; four nightlights show the way); the back of the fireplace is the object
`bhvTbtFirePanel`. From the attic a hatch (1200..1600, 700..1100) drops back into the bedroom.
Upper hall: runner, telephone table (520, 960), rocking horse (-330, 880), a portrait on the south wall (240, 1240) whose eyes follow Mario.

**Puzzle** (sign 188): three dolls sit at the tea table (1380, 420); the fourth chair, yellow, stands empty at (860, 420),
seat at y 114. When Mario has stood on it for half a second, the camera shows the fireplace: the fire (`bhvTbtFire`) hops out in three
hops and stays beside it at (1880, 0, -1190), then the panel sinks by 366. The fire burns whoever touches it, before and after. It stays open until the course is entered anew (`sFireOpen`), and the
chimney outside smokes from then on. In the attic: ten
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
there; 4: five marbles instead of three (running up blindly there costs lives); 5: six flying books instead of three. No star depends on the act; each was won in
its own act, from the painting on (`pass_act1` ... `pass_act6`).

## Machines (`levels/tbt/machines.c`)

Model ids are in `tbt_models.h` (all 51 used, 0x35-0x53 and 0x03-0x16: **the next model needs an old one to go**, `build.py` stops with an IndexError), `TBT_LOAD_MODELS()` is in the script. Collision data is named `tbt_<model>_collision`.

| Behavior | Parameters | What it does |
|---|---|---|
| `bhvTbtTrain` | byte 2: 0 engine, 1-3 cars; byte 1 (engine): the star | Follows `tbt_track_path` (281 points, closed, 28063 long) at 25 on the floor, 18 uphill, 16 on the bridge, 26 downhill. Whistles and halts 150 frames at the station. Cars 640 apart. Carries Mario round the curves, also when he jumps straight up (`sTrain.under`). Who stands on the rails is tossed aside, 1 damage. A car that the camera is in isn't drawn while Mario rides. On a slope the cars' collision is sheared, not turned (`load_upright_collision`): walls stay upright, or the leaning cargo is a ceiling and squashes who stands at it |
| `bhvTbtYoyo` | byte 2: number 0-2 | Hang from the bed at 8000, 9300, 10600 on the track (`tbt_yoyo_places`), 1 damage, pull up for the higher cars |
| `bhvTbtDomino` | byte 2: place, 0 the smallest | 15, 240 to 1700 high, `tbt_domino_chain` has pivot x, z, yaw, height. Number 0 falls when hit, dived or pounded, or when pushed for 12 frames; the others only rock, and so does number 0 if Mario comes from its front (`mario_before_domino`). A standing one that hides Mario from the camera is drawn as glass (`..._CLEAR`). Each strikes a higher note of a toy piano. How far one can fall is computed from the one after it |
| `bhvTbtChestLid` | byte 1: the star | Opened by the last domino, lets the star rise |
| `bhvTbtJackBox`, `...Lid`, `...Crank`, `...Clown` | | (-3880, 0, 4250), yaw 42. After 12 frames on the lid the crank turns to "Pop goes the weasel" for 48 frames, then Mario flies: 155 upwards, twirling, steerable. Two shots: the box from the front while the tune plays, then 22 frames from below with the moon in the picture |
| `bhvTbtMobile` | | 0x55 a frame. Carries the star with index 5 (moon) and the 1-up above y 2500 (cloud) |
| `bhvTbtTop` | | Dances. With Mario on it, it winds up for 50 frames and throws him: 94 upwards, 16 where the stick points, or outwards. Its side is an invisible drum of its own (`top_wall`, r 392) that only pushes, so that the slanted disc can't squash him |
| `bhvTbtPianoKey` | byte 2: note 0-12, byte 4: 1 for black | Sinks by 42 and plays. Scale walked from 1 to 8: five coins. 1 1 5 5 6 6 5 hopped: a 1-up at (3950, 560, 1370). Once each |
| `bhvTbtMarble` | byte 2: place 0-4 | r 125, 17 a frame down `tbt_marble_path`, from wall to wall. 1 damage with a knock back. Drops into the hopper again at the top |
| `bhvTbtDoll`, `bhvTbtDollHead`, `bhvTbtFirePanel` | | see the puzzle |
| `bhvTbtPlane` | | Paper plane on the bookshelf. 18 frames after Mario stands on it, it sails along `tbt_plane_path` (`track.plane_path`) at 42 past the window to the quilt near (-4080, 1720, 900), through three lines of coins; who stands still gets all 15. Camera behind it. Goes back when Mario has left. He can jump off at any time. If the hundredth coin was one of his, the star flies along (`plane_takes_star`), otherwise it would hang in the air |
| `bhvTbtCannonRest` | byte 2: degrees to each side, 38 | Keeps the cannon within 166 +- 38 degrees: balloon and stacking rings, but not the bookshelf (star 4) |
| `bhvTbtGlass` | byte 2: number in `GLASS` | Gate, the blocks O and Y beside it, ruin and rim of the tank, stacking rings: drawn as glass while one of its boxes hides Mario. Place, models and boxes come from the dict `GLASS` in `machines.py`; for the next big thing add a line there (and two models, see above) |
| `bhvTbtFire` | | The parlour's fire, see the puzzle |
| `bhvTbtAirStone` | | Bubbles in the tank |
| `bhvTbtArrival` | | Camera of the first 2 seconds, ends 24 frames after landing or on any input |
| `bhvTbtTeddyHead` | | Turns to Mario, up to 62 degrees, when he is on the bed or higher and within 3400 |
| `bhvTbtChimney` | | Smokes once the fireplace is open |
| `bhvTbtRocker`, `bhvTbtPortraitEyes` | | Doll's house, upper hall: the horse rocks until somebody comes near or looks; the eyes follow |

Sounds are vanilla effects, except two in the shared sequence table: `SEQ_TBT_NOTE` (one toy piano note, `cc_play_note(seq, semitones)`),
`SEQ_TBT_WHISTLE`, made by `expansion/music/tbt_toys.py`. Scenes use `cc_watch()` from `include/cc_objects.h`: call it every frame with a camera
position and focus; the camera returns to Mario when the calls stop. A star's scene can't start while it runs.
`cc_dive_camera(depth)`, called every frame (here by fish number 0), says how deep below the surface Mario has to be for the camera to go under water with him:
the game's 800 is more than the tank is deep.
`hides_mario()` in `machines.c` tells whether a box is between camera and Mario; use it for the next big thing that gets in the way.

## Foes

| | Where | |
|---|---|---|
| `bhvTbtSoldier` | castle: east wall and yard always, gate, north wall by act | byte 2: half of the beat in 100 units. Marches, salutes, charges, runs down, walks back. Never further than 520 from his beat (`SOLDIER_LEASH`), so that the one before the gate doesn't come up to those who wait for the train. The one in the yard walks in its east, (750, -150): in the south the way up begins. 3 coins |
| `bhvTbtDustBunny` | five under the bed, two on top of the bookshelf | sit until Mario comes near. 1 coin |
| goombas | three on the rug (2000, -500), two single, five tiny ones before the drawers (3050, -2300) | |
| Koopa (-300, -3600), two bob-ombs in the yard, two fly guys over the bed, flying books on the shelf, a Bub in the tank | | |
| `bhvTbtFish` | five in the tank, harmless | byte 2: number. The game's own fish would leave through the glass |
| Doll's house | three boos upstairs, two haunted chairs in the kitchen (`bhvTbtChair`, the game's own at 1.65 times the size) | |

Hearts: (760, 100, -300) in the castle.

## Coins, lives, secrets

Area 1: 256 coins (blue and red ones counted by their worth, no foes and no piano), area 2: 46, none tied to an act: the 100-coin star
is possible in every act.
Blue coin switch on the bed (-3900, 1750); the six coins lie up the bed and can be done in time on foot.
1-ups: window sill, behind the drawers (6360, 0, -6200), on the yellow balloon, on the mobile's cloud, in the gutter of the doll's house, the star song on the piano;
doll's house: on the bathroom cupboard, three in the attic. The balloon's basket has five coins.
Fading warps 0x0C under the bed (-6200, -2450) <-> 0x0D behind the clock on the drawers (4800, 2200, -5900).

## Dialogs (`src/port/text/tbt.inc.h`)

180 on entering, 181 start, 182 castle, 183 station, 184 dominoes, 185 bookshelf, marble run and paper plane, 186 jack, 187 hall and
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
| `pass_act1` ... `pass_act6` | each act from the painting to its star on foot, without `tp` |
| `soldier`, `soldier_leash`, `dust_bunny` | own foes; the guard leaves the platform alone |
| `train_slope` | down the bridge between cab and cargo without being squashed |
| `fire_burns` | the parlour's fire |
| `coins100_plane` | the hundredth coin on the paper plane, its star is taken at the bed |
| `arrival` | the way in through the painting, up to walking |
| `paper_plane`, `domino_front`, `cannon_limit` | the ride with its 15 coins; the first domino holds from the front; the cannon turned as far as it goes doesn't bring star 4 |
| `stuck_teddy`, `stuck_books`, `top_side`, `kitchen_ceiling` | places where Mario once got stuck, squashed or through a ceiling |
| `blue_coins` | |
| `route_drawers`, `route_aquarium`, `route_dolls_house` | ways |
| `gutter` | up the drainpipe, coins and 1-up in the gutter, and the slide down the roof ends there standing |
| `window_seat`, `behind_drawers`, `mobile_cloud`, `cannon`, `piano_song`, `cupboard`, `fire_panel` | the 1-ups, each is really taken |

`coursestars` counts stars, it doesn't tell which one: the `state` line shows them as bits (`courseStars=0x02` is star 2).
The jumps of the bot are timed by frames, so moving a block or board can break a test without breaking the way. In `star4_marble_run` the
bot runs without looking, the `wait` after `tp` decides whether it meets a marble. `fast on` after `boot` makes a run take a second.

## Good to know

- The harness's `warp tbt 2 0x0B` puts Mario outside the door, into nothing. Use node 0x0E. Walking through the door is right.
- A ledge needs a front at least 130 high to be grabbed, and 160 of headroom above it, or Mario gets stuck under the next board.
- A step of more than about 30 stops a walking Mario: station and doorstep have an invisible ramp over their steps.
- Lying dominoes: only the first one has its whole back as collision, of the others the lower half is left out, because of two floors close
  together the game takes the wrong one.
- White keys have no side walls and overlap by a hair: otherwise a sunken key is a pit with walls 42 high.
- Keep things out of the way of the guards, who stop at walls and edges.
- Every hole narrower than 160 in height or 100 in width needs a filler: a slide or a backflip gets Mario in, nothing gets him out.
- **A steep floor must end over a drop or on flat ground, never against a wall.** In the slide on it A does nothing, and Mario stays for ever.
  That was so on the doll's roof, on the skirting board behind tank and toy chest, between the folds of the hanging quilt and at the corner of the bookshelf.
- Of two floors within reach the game takes the first in its list, sorted by the highest corner: a slope that begins higher up beats the flat floor that
  lies above it here. So a slope's collision has to stop where the flat part begins.
- A thin rim counts as a wall for foes, not for Mario: the rug's collision has no side, or a guard who left it could not come back.
- `tp` puts the camera behind Mario even if a wall is there. A dark picture right after `tp` says nothing; walk there.
- Random play that takes a star or falls out of the world ends in a crash on this branch (see "Warps"): that is no fault of the course.
- Triangles: area 1 27917 (7416 collision), area 2 12314 (1089), without the objects. In act 4 the game reports 209 objects. At normal speed about 1000 frames of act 4 took
  as long as the same in Bob-omb Battlefield (45 s, so both ran at the frame limit), with two and a half times the processor time. Measured on one Mac only.

## After the critics

A play-tester and an art director went through the course. What they found is changed, except:

- **Skylight from the attic to the roof of the doll's house: not built.** The roof is too steep to stand on: put on the ridge, Mario slides off at once and
  can't even jump (tried). It would need a flat place up there, and from 2700 a backflip of about 500 would come close to the moon's seat at 3204 and
  star 6 without Jack (reckoned, not tried). Instead the attic pays with its 1-ups, the fireplace stays open, the chimney smokes, and the roof got its
  gutter and drainpipe.
- **Camera behind big things that don't move**: dominoes, castle front, tank and stacking rings turn to glass. The others are static geometry; the camera's own
  dodging has to do there. In the yard C-buttons still turn it only as the close camera allows.

The second round changed the castle's south wall (thinner, glass), the yard, the train's collision, the tank's camera, the hidden stair and the fire.

## What is left

1. Exits, death and star select after the merge: LEVEL_CASTLE area 4 doesn't exist on this branch.
2. Nobody has heard the sounds yet. They were chosen by where the original uses them; the toy piano and the whistle were only looked at as data.
3. Who stands still on a wagon may be hit by one or two of the yoyos under the bed and pushed off, by where he stands: of 14 moments to get on, tried 15 frames apart,
   2 brought a Mario who never touched the stick to the star. Dodging the yoyos with the stick wasn't tried.
4. Played by scripts only. Searched for traps in two ways: with the game's own movement code outside the game (hundreds of thousands of random runs, against the static
   collision), and with about fifteen hundred short random plays in the real game around the machines, which found no place without a way out. No person with a controller
   has played it since.
