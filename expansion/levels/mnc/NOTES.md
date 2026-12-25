# 19 Midnight Carnival (`mnc`)

State: **the world is finished, nothing moves yet.** Terrain, buildings, light, sky, coins, secrets, warps, signs and all
machine models stand in place. Still to do: machines, enemies, stars, balloons (see "What is left").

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
| `places.py` | back lot, grove, scrapyard, teacups, lamps and trees, signs, coins and secrets (`treasure`) |
| `count.py` | triangles per part, `blender -b --python expansion/levels/mnc/count.py < /dev/null` |
| `floors.py` | `python3 floors.py 1 2`: places where the game would find a lower floor instead of the one Mario stands on |
| `levels/mnc/` | `script.c`, `objects.h/.c`, `behaviors.c`; `mnc_assets.*` and `mnc_skybox.c` are generated |

## Map, area 1

Start (0,640,6500) on a terrace, looking north through the arch at the wheel and the moon.

| Zone | Where | Height |
|---|---|---|
| arch, midway with stalls | z 4250 / x -550..550, z 1900..4300 | 0..150 |
| plaza with moon fountain (120,-550) | circle r 1950 round (0,0); kerb ring r 2400 | 150 |
| carousel | (-1180,100), deck r 820 at y 164, canopy up to about 1390 | 150 |
| high striker | (1500,-350), pad (1255,172,-298), diving tower beside it | 150 |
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

## Models and objects

| Model id | Geo | Now placed as `bhvMncScenery` | Origin |
|---|---|---|---|
| 0x03 | wheel (rim, spokes, star) | (0,2080,-4250) | hub |
| 0x04, 0x05 | gondola red, blue | 8, every 45 degrees, r 1420 | the pin; the floor hangs 380 below, r 224; roof r 175 |
| 0x06 | carousel | (-1180,164,100) | middle of the deck |
| 0x07, 0x0F | horse white, dark | 4 at r 650, 4 at r 440, y 209-279 | belly pole at deck height |
| 0x08 | puck | (1457,350,-341) yaw -78 | middle |
| 0x09 | bell | (1412,1510,-331) yaw -78 | |
| 0x0A | pad, 46 high, r 162 | (1255,172,-298) | underside |
| 0x0B | cart | (4750,620,250) yaw 180 | top of the deck |
| 0x0C | balloon | loaded, not placed | middle |
| 0x0D | trapeze | area 2, (+-420,940,0) | the seat |
| 0x0E | spotlight cone | area 2, 3 at y 2290 | lamp; hangs down |

0x10-0x16 and 0x35-0x53 are free. Groups 1 and 10 (Boos) are loaded.

`bhvMncScenery` (`levels/mnc/objects.*`): stands still, solid. BB = model id, which picks the collision from the table in
`objects.c`. Give the machines behaviours of their own and change the `machine(...)` calls in `rides.py` / `bigtop.py`.

Dialogs (final, `src/port/text/mnc.inc.h`): 216 start, 217 wheel, 218 high striker, 219 coaster, 220 big top, 221 balloons,
222 back lot, 223 cannon, 224 helter-skelter, 225 carousel, 226 inside the tent. 227 is free.

## Machines to build

| Machine | Plan |
|---|---|
| Wheel | one turn in 60 s (1800 frames), so that the bottom moves to +x and the **east side rises**. Gondolas: pin = hub + 1420 (sin a, cos a), always level; solid floor carries Mario. At the bottom the floor passes 14 above the stage (280 to 266) |
| Coaster cart | waits at (4750,620,250), starts when Mario stands on it; follows `mnc_track`; about 25 a frame, slower up the lift hill, faster down; leaps the gap; goes round to the station. Reset when Mario falls off. The tunnel is 535 high and nothing stands on the deck, but no cart has driven it yet |
| Carousel | one turn in about 20 s; horses rise and fall 70 in opposite phase; the deck must turn Mario too |
| High striker | the height of a ground pound on the pad decides how far the puck rises: local y 200 to 1360, the bell hangs there. Suggestion: rise = fall height x 1.15, bell from about 1000, so only the top board (890 above the ground, with a jump) rings it |
| Trapezes, spotlights | swing +-35 degrees about (x,2300,0), 4 s; the light cones wander over the ring |
| Teacups | (2450,-2150), static so far; could turn |

## Stars

| Index | Name | Place and way |
|---|---|---|
| 0 | RIDE THE GIANT WHEEL | on the balcony of the helter-skelter, south side, (2700,2870,-3600). Ride up on the east side and jump to the plank (end x 1520, y 2700) when the gondola's floor is a little above it, about 45-50 degrees over the horizontal. Test `gondola_plank` does the jump from the still wheel. Then down the slide |
| 1 | BIG BOO UNDER THE BIG TOP | area 2: `bhvBalconyBigBoo`, `MODEL_BOO`, param 0x01000000, about (0,100,-300). The star marker stands at (0,320,300) |
| 2 | RING THE HIGH STRIKER | star over the pad when the bell rings. Climb: crate 190, boards 240 / 440 / 660 / 890 above the ground, all single jumps |
| 3 | RUNAWAY GHOST COASTER | on the signal box, (-2560,1590,-5830). Hop off to the left (south) after the leap |
| 4 | RED COINS AFTER DARK | over the camp fire, about (-3900,350,3350). All eight coins lie in the back lot |
| 5 | POP THE FIVE BALLOONS | star by the moon fountain (120,450,-150). Balloons: over the arch (0,900,4250), above the carousel (-1180,1550,100), Mount Boo (4500,2050,4210), mast in the nest (-4050,3000,-1250), pier mast (-3330,1000,-6110) |

Balloon heights are suggestions, not tried: arch roof by the pole (-620,4020); carousel roof with a jump from the edge of the hill;
Mount Boo on foot over the ramps; the nest by cannon; the pier by its mast.

100 coins: 110 yellow + 8 red (16) + 6 blue (30) = 156, all in area 1 and in every act. Enemies add more.

Enemies are still missing (at least 12 of 4 kinds). Room for them: midway and plaza (Goombas), back lot and Mount Boo (Boos), grove and
scrapyard, jetty, organ stage. Hearts: (-3450,3700), (3300,200).

Secrets: 1-ups in the dead-end alley under the ramp bridge (4500,2190), in the arch pole, at the broken end of the rails (1426,2150,-6348),
in the worn-out gondola; blue switch (1750,-3450) for coins round the helter-skelter.

## Tests

`tools/harness/run.py expansion/levels/mnc/tests/<name>.txt`. All passed with the world standing still:
`route_park`, `route_east`, `route_coaster` (on foot along the rails), `warp_tent`, `warp_rings`, `big_top_inside`, `gondola_plank`,
`diving_tower`, `cannon_nest`, `poles`, `red_coins`, `signs_switch`, `water`.
Several put Mario near with `tp`; the climb, jump or walk itself is real input. When the machines move, `gondola_plank` (needs a
gondola waiting at 45 degrees), `poles` (carousel roof) and `route_coaster` have to be adapted.

## Good to know

- Collision walls must be exactly vertical. A wall that leans by a hundredth counts as a floor.
- The coaster can be walked everywhere except up the plunge (track index 165-180), which is too steep on purpose.
- The nest's mast is a pole without a wall, so that a flying Mario grabs it instead of bouncing out.
- The cannon looks at the tent when it opens; without any correction the shot lands in the nest.
- Running along the coaster past the gap drops Mario into the lake; jetty, boat landing and both beaches lead out.

## What is left

1. Machines, enemies, stars, balloons as above, with one test each.
2. Area 1 has 23500 visible and 7700 collision triangles, well over the guideline of 9000 and 5000. It ran at full speed on this Mac;
   if it has to shrink, start with trestle, arch and the pools of light.
3. Act-specific objects do not exist yet. The music plays in both areas; nobody has listened to it.
4. `floors.py` still lists 39 sample points, off by 20-150 units, at a foot of the wheel, the teacups' rim and the ghost's edge. Harmless in the tests.
