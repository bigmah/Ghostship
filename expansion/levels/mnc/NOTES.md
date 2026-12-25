# 19 Midnight Carnival (`mnc`)

State: **playable from start to end.** World, machines, enemies, seven stars, both areas, warps and dialogs work, each with a test.
Small things under "What is left".

x = east, z = south, y = up. All numbers below are game units; everything comes from `layout.py`.

## Files

| File | Contents |
|---|---|
| `layout.py` | every coordinate; change places here |
| `plan.py` | top view with heights: `python3 plan.py out.png` |
| `land.py` | terrain out of zones (outline, height); later zones lie over earlier ones |
| `tex.py`, `materials.py`, `props.py` | own textures, materials (`bulbs*` run by themselves: scrolling with steps), small builders |
| `park.py` | class `Park` (`ground`, `put`, `glow`, `pool`, `lamp`), ground, cliffs, entrance, midway, plaza |
| `rides.py` | coaster, station, wheel, carousel, high striker, helter-skelter, ghost mountain, cannon, and their moving models |
| `bigtop.py` | tent outside; area 2 |
| `places.py` | back lot, grove, scrapyard, teacups, lamps and trees, signs, coins, red coins, blue switch, warps, secrets (`treasure`) |
| `cast.py` | who and what is where in which act: stars, balloons, rewards at the machines, enemies, boxes, and everything in area 2 (`big_top`) |
| `count.py` | triangles per part, `blender -b --python expansion/levels/mnc/count.py < /dev/null` |
| `floors.py` | `python3 floors.py 1 2`: places where the game would find a lower floor instead of the one Mario stands on |
| `levels/mnc/` | `script.c`; `objects.h` (models, behaviors), `behaviors.c`; logic in `objects.c` (scenery, confetti, helpers), `rides.c` (wheel, carousel, teacups, trapezes, spotlights), `coaster.c` (cart, tunnel spooks), `games.c` (striker, balloons, hoops, brass ring, show); `mnc_assets.*` and `mnc_skybox.c` are generated |

## Map, area 1

Start (0,640,6500) on a terrace, looking north through the arch at the wheel and the moon.

| Zone | Where | Height |
|---|---|---|
| arch, midway with stalls | z 4250 / x -550..550, z 1900..4300 | 0..150 |
| plaza with moon fountain (120,-550) | circle r 1950 round (0,0); kerb ring r 2400 | 150 |
| carousel | (-1180,100), deck r 820 at y 164, canopy up to about 1390 | 150 |
| high striker | (1500,-350), pad (1255,172,-298), climbing tower beside it | 150 |
| giant wheel | hub (0,2080,-4250), turns in the x-y plane, boarding stage at z -3640..-3950 | stage 266 |
| helter-skelter | (2700,-4150), balcony at 2700, plank to x 1520, slide ends near (1800,150,-3570) | 150 |
| big top on its hill | (-4050,-1250) r 1120; way in at (-2900,-1250); nest at y 2500, mast to 3060 | 700 |
| east terrace: station, cannon | x 2880..6900, z -2100..2100; platform (4340,605,280); cannon (3480,-1190) | 450 |
| Mount Boo | steps at 980 / 1420 / 1840, top (4500,1840,4210); the coaster runs through its mouth (2965,2930) | |
| back lot | caravans round a camp fire (-3900,86,3350), x -5600..-1700, z 2400..4900 | 0..90 |
| grove, boathouse, pier | (-4300,-4780); pier x -3330, z -5080..-6320, boat landing on its west side | 150 / 140 / 16 |
| lake, jetty | z < -5150, water at -60; jetty x -2300..3500, z -5000..-5400 at 40, two slipways at x -1700 and 1800 | |
| scrapyard | worn-out gondola (5450,-3250), under the lift hill | 150..340 |
| signal box | platform (-2560,1440,-5830), beside the track after the gap | |

Coaster: `mnc_track[388]` (C data in `mnc_assets.inc.c`, declared in `objects.h`), a closed loop, about 100 between
points, y = top of the deck. Index 0 is (4750,620,1100), direction: north through the station, lift hill (index 25-70), top 2370,
gap in the rails from x 1350 to x -1250 (index about 96-124, points go on in an arc through the air), signal box beside
index 137, plunge (index 165-180, 40-50 degrees), behind the tent, over the back lot (260-280), over the midway (290-320),
through Mount Boo (340-360), station.

## Area 2, inside the big top

Ring r 1100 round (0,0,0), Mario enters at (0,0,1960). Organ stage (0,120,-2100). Four king poles at (+-1018,+-1018) with
platforms at y 900, each with a climbing pole 380 beside it; planks at x = +-928 join north and south. Trapezes at
(+-420,940,0), lights at y 2290. Tubs at (+-560,130,-420) and (0,190,-760). The world ends in the seats (r > 1700).

## Warps

Area 1: 0x0A start, 0x0B tent -> area 2 node 0x0A, 0x0C comes out of the tent at (-2420,700,-1250), 0x10 <-> 0x11 fairy rings at
(1500,231,5150) and (-5150,150,-4380), 0xF0/0xF1 -> castle area 6 nodes 0x32/0x64. Area 2: 0x0A arrival, 0x0B -> area 1 node 0x0C, 0xF0/0xF1.
Castle area 6 is in another branch: until it is merged, a star exit or a death ends in a crash here.

## Models

| Id | Model | Origin |
|---|---|---|
| 0x03 | wheel (rim, spokes, star) | hub |
| 0x04, 0x05 | gondola red, blue | the pin; the floor hangs 380 below, r 224 |
| 0x06 | carousel | middle of the deck |
| 0x07, 0x0F | horse white, dark | belly pole at deck height |
| 0x08, 0x09, 0x0A | puck, bell, pad (46 high, r 162) | middle, middle, underside |
| 0x0B | cart, open, seat at 88 | top of the deck |
| 0x0D | trapeze | the seat |
| 0x0E, 0x3D | spotlight cone, pool of light on the floor | lamp, middle |
| 0x35-0x39 | balloon red, blue, gold, green, purple | middle |
| 0x3A-0x3C | confetti red, gold, blue | middle |
| 0x3E | hoop, opening r 165 | foot |
| 0x3F, 0x40, 0x41 | teacup dish, cup, golden cup | middle, underside |
| 0x42 | brass ring | middle |

Free: 0x0C, 0x10-0x16, 0x43-0x53. Vanilla groups 1 and 10 and `script_func_global_18` (Scuttlebug, Mr. I) are loaded.

## Machines and other objects

BB = second byte of the parameters, AA = first byte. Machines carry Mario by publishing their velocity (`mnc_move_to`), the
floor stays level while the model tilts (`mnc_draw_tilted`). `mnc_ride_camera` holds the view during a ride; a press of a C
button gives the camera back until Mario gets off.

| Behavior | What it does | Parameters |
|---|---|---|
| `bhvMncScenery` | stands still, solid | BB = model id, picks the collision in `objects.c` |
| `bhvMncWheel` | one turn in 60 s, bottom towards +x, so the **east side rises**. Makes eight `bhvMncGondola`, which sway when Mario lands. Camera between the rims looking out, over the top a view across the park; none near the stage | none |
| `bhvMncCarousel` | one turn in 20 s, makes eight `bhvMncHorse` that rise and fall | none |
| `bhvMncBrassRing` | (-315,730,100), only from the back of a horse; 1-up, once per visit | none |
| `bhvMncTeacups` | dish (2450,-2150) with five `bhvMncCup`. A cup with Mario in it spins up for 75 frames, then throws him up spinning, high enough for the coins above | none |
| `bhvMncCart` | waits at (4735,618,258). Mario steps in: bell, lift hill with chain, leap over the gap, brakes at the signal box, plunge, tunnel, station. Full lap: 1-up, once per visit. Empty it hurts whoever stands in front of it, and it is back at the station once Mario is far away. **Act 4: doesn't stop at the station while Mario is in it** | none |
| `bhvMncSpook` | leaps out in the tunnel as the cart comes | BB = 1 laughs |
| `bhvMncStrikerPad` | makes puck and bell. A ground pound from height h: puck rises in proportion, `PUCK_FULL` 940 rings the bell. The first ring drops the star, later ones five coins | AA = star index |
| `bhvMncBalloon`, `bhvMncBalloonGoal` | pop at a touch, with a count; the goal makes its star after the fifth | BB = colour; AA = star index |
| `bhvMncTrapeze` | area 2, (+-420,940,0), 5 s, opposite phase, seats almost touch in the middle | BB = 0 / 1 phase |
| `bhvMncSpotlight` | area 2, lamps at y 2290 | BB 0 follows Mario, 1 and 2 wander, or light Big Boo and his star |
| `bhvMncHoop` | area 2: jump through for five coins, through both for a 1-up | none |
| `bhvMncRingmaster` | act 2: when Mario enters the ring Big Boo appears on the tub (0,190,-760), dialog 227, boss music, confetti at the end | AA = star index |

Dialogs (`src/port/text/mnc.inc.h`): 216 start, 217 wheel, 218 high striker, 219 coaster, 220 big top, 221 the balloon man (act 6),
222 back lot, 223 cannon, 224 helter-skelter, 225 carousel, 226 inside the tent, 227 Big Boo's announcement.

## Stars

| Index | Name | Place and way | Act |
|---|---|---|---|
| 0 | RIDE THE GIANT WHEEL | (2700,2830,-3600), balcony of the helter-skelter. Ride up on the east side, jump to the plank (end x 1520, y 2700) when the gondola's floor is a little above it. Down again by the slide | all |
| 1 | BIG BOO UNDER THE BIG TOP | area 2, three ground pounds; the star comes to the marker (0,210,300) | 2 |
| 2 | RING THE HIGH STRIKER | climb crate 190, boards 240 / 440 / 660 / 890 above the ground, ground pound from the top one onto the pad | all |
| 3 | RUNAWAY GHOST COASTER | signal box (-2560,1590,-5830). Hop off to the left (south) after the leap, while the cart brakes | all |
| 4 | RED COINS AFTER DARK | over the camp fire (-3900,400,3350); all eight coins in the back lot | all |
| 5 | POP THE FIVE BALLOONS | appears at (120,450,-150). Balloons: (0,1010,4250) over the arch, (-1180,1560,100) carousel roof, (4500,2090,4210) Mount Boo, (-4050,3010,-1250) nest, by cannon, (-3330,1010,-6110) pier mast | 6 |
| 6 | 100 coins | 156 in area 1 without enemies and boxes, in every act | all |

Acts: 2 the show (in the others four Boos rehearse in the ring), 4 the runaway cart, 5 four more Boos in the back lot, 6 balloons and
the balloon man at (-480,1700).

## Enemies and secrets

Area 1: 4 Goombas and 2 triplets (plaza, Mount Boo), 3 Bob-ombs, 3-8 Boos (back lot, Mount Boo; the washing poles are quiet except in act 5), 3 Fly Guys, 2 Amps (cannon, pier),
Chuckya (scrapyard), 2 Scuttlebugs and Mr. I (grove). Area 2: Boos or Big Boo, mad piano on the organ stage.

1-ups: top of the wheel (0,3190,-4250), brass ring, full lap, both hoops, between the trapezes, dead-end alley under the ramp bridge (4500,2190),
arch pole, broken end of the rails (1426,2150,-6348), worn-out gondola. Blue switch (1750,-3450), its coins go round the helter-skelter.
Koopa shell in the box on the jetty (3150,-5200), good for surfing the lake. Coins: boxes at (-1650,2750) and (6050,-900), three crates.

## Tests

`tools/harness/run.py expansion/levels/mnc/tests/<name>.txt`. All pass.

- Stars, each ends with the star collected: `star0_giant_wheel`, `star1_big_boo`, `star2_high_striker`, `star3_ghost_coaster`,
  `star4_red_coins`, `star5_balloons`, `star6_hundred_coins` (99 coins are given, the hundredth is real).
- Machines: `machine_wheel` (full turn), `machine_carousel`, `machine_teacups`, `machine_trapeze`, `machine_hoops`, `machine_coaster`
  (full lap), `machine_coaster_runaway` (act 4), `machine_empty_cart`, `balloon_man`.
- Warps and ways: `warp_tent`, `warp_rings`, `cannon_nest`, `big_top_inside`, `route_park`, `route_east`, `route_coaster` (on foot along the
  rails), `poles`, `signs_switch`, `water`.

`tp` brings Mario near in many of them; the climb, jump, ride or walk itself is real input. The star tests stop as soon as the star counts,
because the exit leads to the castle (see Warps). Wheel, carousel and
trapezes count from the start of the level, so the waits at the beginning of their tests are part of the choreography. Only one `boot` per script: with two, the last act holds for the whole script. `expect hp`
counts wedges, 8 is full.

## Good to know

- Collision walls must be exactly vertical. A wall that leans by a hundredth counts as a floor.
- The coaster can be walked everywhere except up the plunge (track index 165-180), which is too steep on purpose.
- The nest's mast is a pole without a wall, so that a flying Mario grabs it instead of bouncing out.
- The cannon looks at the tent when it opens; without any correction the shot lands in the nest.
- Running along the coaster past the gap drops Mario into the lake; jetty, boat landing and both beaches lead out.

## What is left

1. Star exit and death need castle area 6 from the other branch; try both after the merge.
2. Area 1 has 23000 visible and 7400 collision triangles, well over the guideline of 9000 and 5000. 943 frames in real time took 34 s including the start, so it holds 30 a second on this Mac;
   if it has to shrink, start with trestle, arch and the pools of light.
3. Nobody has listened to the music or the machines' sounds; the harness plays no sound. Volumes may need a hand.
4. In the lowest eighth of the wheel's way up, a brace of its frame passes in front of the camera for a moment.
5. `floors.py` still lists 37 sample points at a foot of the wheel and at the edge of Mount Boo, off by 20-150 units. Harmless when tried.

Shared changes made for this course: `hold_camera` in `src/game/camera.*`, harness values `star0`..`star6` and `yaw`.
