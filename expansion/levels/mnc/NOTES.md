# 19 Midnight Carnival (`mnc`)

State: **playable from start to end.** World, machines, enemies, seven stars, both areas, warps and dialogs work, each with a test, and every act has a
complete pass from the start to its star. Two rounds of critics went through it; every finding was worked on (sections "After the critics" and
"The second critic"). Small things under "What is left".

x = east, z = south, y = up. All numbers below are game units; everything comes from `layout.py`.

## Files

| File | Contents |
|---|---|
| `layout.py` | every coordinate; change places here |
| `plan.py` | top view with heights: `python3 plan.py out.png` |
| `land.py` | terrain out of zones (outline, height); later zones lie over earlier ones |
| `tex.py`, `materials.py`, `props.py` | own textures (`cut()` gives every cut-out a clean edge), materials (`bulbs*` run by themselves: scrolling with steps), small builders (`globe()` lamp glass, `spruce()` fir with a body, `beam_planes()` soft beams of light) |
| `park.py` | class `Park` (`ground`, `put`, `glow`, `pool`, `lamp`), ground, cliffs (`fence_off`: invisible wall along their edge), entrance, midway with stalls, plaza, `halos` (list of all shines for `halos.c`) |
| `rides.py` | coaster, station, boom, wheel, carousel, high striker, helter-skelter, ghost mountain, cannon, and their moving models; `rail_` = handrail, `upright` = wall that looks at a point |
| `bigtop.py` | tent outside with the artists' back door; area 2 with its stands |
| `places.py` | back lot with camp fire, coaster yard (`yard`), alley behind the tent (`alley`), grove, scrapyard, teacups, lamps and trees, signs, coins, red coins, blue switch, warps, secrets (`treasure`) |
| `cast.py` | who and what is where in which act: stars, balloons, rewards at the machines, enemies, boxes, ghost guests (`guests`), and everything in area 2 (`big_top`) |
| `count.py` | triangles per part, `blender -b --python expansion/levels/mnc/count.py < /dev/null` |
| `floors.py` | `python3 floors.py 1 2`: places where the game would find a lower floor instead of the one Mario stands on |
| `levels/mnc/` | `script.c`; `objects.h` (models, behaviors), `behaviors.c`; logic in `objects.c` (scenery, confetti, helpers), `rides.c` (wheel, carousel, teacups, trapezes, spotlights), `coaster.c` (cart, boom, tunnel spooks), `games.c` (striker, balloons, hoops, brass ring, show), `guests.c` (guests, ducks, camp fire, searchlights, alarm, Chuckya's keeper, slide camera, opening view), `halos.c` (shine round the lamps); `mnc_assets.*` and `mnc_skybox.c` are generated |

## Map, area 1

Start (0,640,6500) on a terrace, looking north through the arch at the wheel and the moon. `bhvMncOpening` holds a view over the
arch for 70 frames and then sinks down to Mario; stick or button ends it at once, and it only plays at the start.

| Zone | Where | Height |
|---|---|---|
| arch, midway with stalls | z 4250 / x -550..550, z 1900..4300 | 0..150 |
| plaza with moon fountain (120,-550) | circle r 1950 round (0,0); kerb ring r 2400 | 150 |
| carousel | (-1180,100), deck r 820 at y 164, canopy up to about 1390 | 150 |
| high striker | (1500,-350), pad (1255,172,-298), climbing tower beside it | 150 |
| giant wheel | hub (0,2080,-4250), turns in the x-y plane, boarding stage at z -3640..-3950 | stage 266 |
| helter-skelter | (2700,-4150), balcony at 2700, plank to x 1430 (`PLANK_X`, also a define in `rides.c`), slide ends near (1800,150,-3570) | 150 |
| big top on its hill | (-4050,-1250) r 1120; way in at (-2900,-1250); nest at y 2500, mast to 3060 | 700 |
| east terrace: station, cannon | x 2880..6900, z -2100..2100; platform (4340,605,280); cannon (3480,-1190) | 450 |
| coaster yard, east of the station | shed (5960,0) with two parked carts, sidings, heap of coal (5940,730) as the way up to the 1-up on the shed's roof (y 1000) | 450 |
| artists' alley | behind the big top, x -5700..-5400, z 1000..-2700: blue lamps, posters, ten coins; back door of the tent above it | 150 |
| Mount Boo | steps at 980 / 1420 / 1840, top (4500,1840,4210); the coaster runs through its mouth (2965,2930) | |
| back lot | caravans round a camp fire (-3900,86,3350), x -5600..-1700, z 2400..4900 | 0..90 |
| grove, boathouse, pier | (-4300,-4780); pier x -3330, z -5080..-6320, boat landing on its west side | 150 / 140 / 16 |
| lake, jetty | z < -5150, water at -60; jetty x -2300..3500, z -5000..-5400 at 40, two slipways at x -1700 and 1800 | |
| scrapyard | worn-out gondola (5450,-3250), under the lift hill | 150..340 |
| signal box | platform (-2560,1440,-5830), beside the track after the gap | |

Coaster: `mnc_track[389]` (C data in `mnc_assets.inc.c`, declared in `objects.h`), a closed loop, about 100 between
points, y = top of the deck. Index 0 is (4750,620,1100), direction: north through the station, lift hill (index 25-70), top 2370,
gap in the rails from x 1350 to x -1250 (index about 96-124, points go on in an arc through the air), signal box beside
index 137, boom (163), plunge (index 160-182, 60 degrees, waxed: `SURFACE_VERY_SLIPPERY`), behind the tent, over the back lot (260-280), over the midway
(290-320), through Mount Boo (335-367), station. `AT_...` in `coaster.c` are such indices: change them together with `layout.py`.

## Area 2, inside the big top

Ring r 1100 round (0,0,0), Mario enters at (0,0,1960). Organ stage (0,120,-2100). Four king poles at (+-1018,+-1018) with
platforms at y 900, each with a climbing pole 380 beside it; planks at x = +-928 join north and south. Trapezes at
(+-420,940,0), lights at y 2290. Tubs at (+-560,130,-420) and (0,190,-760). The stands are five solid rows
(r 1700..2400, 95 high each) full of ghosts, Mario can hop up them; the canvas at r 2400 ends the world.

## Warps

Area 1: 0x0A start, 0x0B tent -> area 2 node 0x0A, 0x0C comes out of the tent at (-2420,700,-1250), 0x10 <-> 0x11 fairy rings at
(1500,231,5150) and (-5150,150,-4380), 0xF0/0xF1 -> castle area 6 nodes 0x32/0x64. Area 2: 0x0A arrival, 0x0B -> area 1 node 0x0C, 0xF0/0xF1.
Castle area 6 is in another branch: until it is merged, a star exit or a death ends in a crash here.

## Models

| Id | Model | Origin |
|---|---|---|
| 0x03 | wheel (rim, spokes, star) | hub |
| 0x04, 0x05 | gondola red, blue; the parasol has no collision, it once cut off the leap | the pin; the floor hangs 380 below, r 224 |
| 0x06 | carousel | middle of the deck |
| 0x07, 0x0F | horse white, dark | belly pole at deck height |
| 0x08, 0x09, 0x0A | puck, bell, pad (46 high, r 162) | middle, middle, underside |
| 0x0B | cart number 13, open, seat at 88, nose +z | top of the deck |
| 0x0C | boom at the plunge | hinge |
| 0x0D | trapeze | the seat |
| 0x0E, 0x3D | spotlight cone, pool of light on the floor | lamp, middle |
| 0x35-0x39 | balloon red, blue, gold, green, purple | middle |
| 0x3A-0x3C | confetti red, gold, blue | middle |
| 0x3E | hoop, opening r 165 | foot |
| 0x3F | teacup dish | middle, underside |
| 0x42 | brass ring | middle |
| 0x10-0x13, 0x4A | guests: plain, top hat, straw hat, bow; worried | feet |
| 0x14, 0x15, 0x16 | searchlight, duck, alarm lamp | lamp, underside, middle |
| 0x43-0x47 | teacups, five patterns | middle, underside |
| 0x48, 0x49 | flames of the camp fire, take turns | ground |

Free: 0x40, 0x41, 0x4B-0x53. Vanilla groups 1 and 10 and `script_func_global_18` (Scuttlebug, Mr. I) are loaded.

## Machines and other objects

BB = second byte of the parameters, AA = first byte. Machines carry Mario by publishing their velocity (`mnc_move_to`), the
floor stays level while the model tilts (`mnc_draw_tilted`). `mnc_ride_camera` holds the view during a ride; a press of a C
button gives the camera back until Mario gets off.

| Behavior | What it does | Parameters |
|---|---|---|
| `bhvMncScenery` | stands still, solid | BB = model id, picks the collision in `objects.c` |
| `bhvMncWheel` | one turn in 60 s, bottom towards +x, so the **east side rises**. Makes eight `bhvMncGondola`, which sway when Mario lands. Camera west of the gondola between the rims, over the top a view across the park; none near the stage. When Mario leaps off, the gondola's camera looks steeply down over the parasol at him, the gap and the plank until he lands (110 frames at most) | none |
| `bhvMncCarousel` | one turn in 20 s, makes eight `bhvMncHorse` that rise and fall | none |
| `bhvMncBrassRing` | (-315,730,100), only from the back of a horse; 1-up, once per visit | none |
| `bhvMncTeacups` | dish (2450,-2150) with five `bhvMncCup`. A cup with Mario in it spins up for 75 frames, then throws him up spinning, high enough for the ten coins above | none |
| `bhvMncCart` | waits at (4735,618,258). Mario steps in: bell, lift hill with chain, leap over the gap, brakes at the signal box, plunge, tunnel, station. Full lap: 1-up, once per visit. On steep track its collision is up to 80 higher than the model (`cart_lift`), or Mario would slide out on the plunge. Empty it hurts whoever stands in front of it; when Mario is lost it waits in the dark of the tunnel (index 346) and rolls into the station when he comes back. **Act 4: it never stops.** It rolls through the station at walking pace, empty or not, and has to be boarded with a jump | none |
| `bhvMncGate` | the boom before the plunge: closed for walkers, opens for the cart | BB = its track index (163) |
| `bhvMncSpook` | leaps out in the tunnel as the cart comes | BB = 1 laughs |
| `bhvMncStrikerPad` | makes puck and bell. A ground pound from height h: puck rises in proportion, `PUCK_FULL` 940 rings the bell. The first ring drops the star, later ones five coins | AA = star index |
| `bhvMncBalloon`, `bhvMncBalloonGoal` | pop at a touch, with a count; the goal makes its star after the fifth | BB = colour; AA = star index |
| `bhvMncTrapeze` | area 2, (+-420,940,0), 5 s, opposite phase, seats almost touch in the middle | BB = 0 / 1 phase |
| `bhvMncSpotlight` | area 2, lamps at y 2290 | BB 0 follows Mario, 1 and 2 wander, or light Big Boo and his star |
| `bhvMncHoop` | area 2: jump through for five coins, through both for a 1-up | none |
| `bhvMncGuest` | ghost of the public: floats, looks at Mario, melts away when he comes within 300 and returns later | AA = mood: 0 queue, 1 stall keeper (never melts), 2 cheers when the striker's bell rings, 3 worried. BB = 0-3 kind |
| `bhvMncDuck` | glides on the counter of the DUCKS stall (900,3440); a touch gives a coin, the fifth a 1-up. The count is five minus the ducks still there, so a visit to the big top in between loses nothing | BB = 0-4 |
| `bhvMncCampfire` | the flames and sparks; `bhvFlame` in the same place burns Mario | none |
| `bhvMncSearchlight`, `bhvMncAlarm` | act 2 beside the tent; act 4 on the station's roof | BB = 0 / 1 |
| `bhvMncKeeper` | holds Chuckya near it (away from the cliff), and while he carries Mario draws Mario back towards him until there is a floor below, at the edge right over his head. Chuckya's throw looks for a floor, but wriggling free with A does not | BB = reach / 50 |
| `bhvMncSlideView` | placed on the helter-skelter's axis: camera outside the spiral while Mario slides, so that the tower never comes between | none |
| `bhvMncOpening` | the first look at the park | none |
| `bhvCannon` | the barrel looks to BB * 256 + 0x4000 and turns 90 degrees each way; the placed yaw does nothing | BB = 0xAB: looks to 330, range 240..60 |
| `bhvMncRingmaster` | act 2: when Mario enters the ring Big Boo appears on the tub (0,190,-760), dialog 227, boss music, confetti at the end | AA = star index |

Dialogs (`src/port/text/mnc.inc.h`): 216 start, 217 wheel, 218 high striker, 219 coaster, 220 big top, 221 the balloon man (act 6),
222 back lot, 223 cannon, 224 helter-skelter, 225 carousel, 226 inside the tent, 227 Big Boo's announcement.

## Stars

| Index | Name | Place and way | Act |
|---|---|---|---|
| 0 | RIDE THE GIANT WHEEL | (2700,2830,-3600), balcony of the helter-skelter. Ride up on the east side, jump to the plank (end x 1430, y 2700) from a gondola whose floor is up to about 200 below or above it (tried at five heights, 8 to 20 frames of run-up). Down again by the slide | all |
| 1 | BIG BOO UNDER THE BIG TOP | area 2, three ground pounds; the star comes to the marker (0,210,300) | 2 |
| 2 | RING THE HIGH STRIKER | climb crate 190, boards 240 / 440 / 660 / 890 above the ground, ground pound from the top one onto the pad | all |
| 3 | RUNAWAY GHOST COASTER | signal box (-2560,1590,-5830). Hop off to the left (south) after the leap, while the cart brakes | all |
| 4 | RED COINS AFTER DARK | beside the camp fire (-3900,400,3000), its marker lies on the ground there; all eight coins in the back lot | all |
| 5 | POP THE FIVE BALLOONS | appears at (120,450,-150). Balloons: (0,1010,4250) over the arch, (-1180,1560,100) carousel roof, (4500,2090,4210) Mount Boo, (-4050,3010,-1250) nest, by cannon, (-3330,1010,-6110) pier mast | 6 |
| 6 | 100 coins | 199 counted in area 1 and 27 in the big top, without enemies and boxes, in every act | all |

Every act looks different, the public stands where tonight's star is: 1 a queue at the wheel; 2 a crowd and two searchlights at the big top, inside Big
Boo's show (in the other acts four Boos rehearse in the ring); 3 a crowd round the high striker that jumps for joy when the bell rings; 4 the runaway cart, alarm
lamps and worried guests on the platform; 5 two more Boos in the back lot and a round at the camp fire; 6 balloons, guests at the fountain and the balloon man
at (-480,1700).

## Enemies and secrets

Area 1: 4 Goombas and 2 triplets (plaza, Mount Boo), 3 Bob-ombs, 3-5 Boos (back lot, Mount Boo; the washing poles are quiet except in act 5), 2 Fly Guys (they go for Mario within 2000: none near the wheel or the pier's mast), 2 Amps (cannon, pier),
Chuckya (scrapyard), 2 Scuttlebugs and Mr. I (grove). Area 2: Boos or Big Boo, mad piano on the organ stage.

1-ups: top of the wheel (0,3190,-4250), brass ring, full lap, both hoops, between the trapezes, dead-end alley under the ramp bridge (4500,2190),
arch pole, broken end of the rails (1426,2150,-6348), worn-out gondola, roof of the cart shed, five ducks, best seat in the big top (-2330,505,0). Blue switch (1750,-3450), its coins go round the helter-skelter.
Koopa shell in the box on the jetty (3150,-5200), good for surfing the lake. Coins: boxes at (-1650,2750) and (6050,-900), three crates.

## Tests

`tools/harness/run.py expansion/levels/mnc/tests/<name>.txt`. All pass.

- **Complete passes**, `pass_act1` .. `pass_act6`: from the start point to the act's star, no `tp`, no god mode, nothing given. The ways, waits and jumps are
  one possible play; when something is moved, expect to correct them.
- Stars, each ends with the star collected: `star0_giant_wheel`, `star1_big_boo`, `star2_high_striker`, `star3_ghost_coaster`,
  `star4_red_coins`, `star5_balloons`, `star6_hundred_coins` (99 coins are given, the hundredth is real).
- Machines: `machine_wheel` (full turn), `machine_carousel`, `machine_teacups`, `machine_trapeze`, `machine_hoops`, `machine_coaster`
  (full lap, and Mario sits still on the plunge), `machine_coaster_runaway` (act 4), `machine_empty_cart`, `balloon_man`, `leap_short` and `leap_long` (wheel to plank: a jump with hardly any run-up, a long jump).
- Places and secrets: `ducks`, `ducks_tent` (two ducks, big top and back, three ducks, 1-up), `shed`, `stands` (hop up the rows, 1-up, and down again).
- Traps and edges: `safe_rails` (11 handrails, 110 frames against each), `safe_traps` (foot of the slide, all caravans), `safe_low_track` (under the lowest
  stretches of the coaster), `safe_edges` (cliffs, plunge), `cannon_limits` (range of the barrel),
  `safe_chuckya` (lured to the cliff, wriggling free, thrown).
- Warps and ways: `warp_tent`, `warp_rings`, `cannon_nest`, `big_top_inside`, `route_park`, `route_east`, `route_alley`, `route_coaster` (on foot along the
  rails), `poles`, `signs_switch`, `water`.

`tp` brings Mario near in many of them; the climb, jump, ride or walk itself is real input. The star tests stop as soon as the star counts,
because the exit leads to the castle (see Warps). Wheel, carousel and
trapezes count from the start of the level, so the waits at the beginning of their tests are part of the choreography. Only one `boot` per script: with two, the last act holds for the whole script. `expect hp`
counts wedges, 8 is full; `action` is only the lowest nine bits (1 idle, 368 in Chuckya's hands). `press A 1` needs `wait 2` behind it, or it is one long press;
the magnitude of `aim` and `goto` goes from 0 to 1. `god on` also sets 99 lives: a test for a 1-up must do without it.

## Good to know

- Collision walls must be exactly vertical. A wall that leans by a hundredth counts as a floor.
- A thin wall that faces both ways throws Mario through: each face pushes to its own side. `rail_` therefore faces the walkway only.
- No step may end under a ceiling lower than 160. If Mario is pushed there (walls do that) he can never move again. So the coaster has no underside where
  it is low; boards (`track_skirt`) close it instead, and their one-sided walls let him out. The slide's foot is boarded up for the same reason.
- `Mesh.flip()` returns a new mesh, it doesn't change the old one.
- The coaster can be walked except between the boom and the bottom of the plunge.
- The nest's mast is a pole without a wall, so that a flying Mario grabs it instead of bouncing out.
- The cannon needs a turn to the right for the nest (sign 223 says so).
- `halos.c` draws all shines of an area in one go. They fade when the camera is nearer than about four times their radius, gone at one and a half.
- Guests of the high striker carry `ACTIVE_FLAG_INITIATED_TIME_STOP`, so they go on cheering while the star's cutscene stops time.
- One object can only play one sound of a bank at a time: two looping ones in the same frame cut each other off for good. So the cart plays the chain *or* the rolling.
- Firs that can't be climbed carry an invisible cylinder that only the camera feels (`SURFACE_CAMERA_BOUNDARY`), or it would sit inside them.
- Running along the coaster past the gap drops Mario into the lake; jetty, boat landing and both beaches lead out.

## After the critics

Play-tester: trap under the slide, traps in the caravans, trap under the stands, handrails, way onto the cliffs, cannon that reached two other stars, climbable plunge,
wheel camera, Big Boo behind his dialog, lines too wide, cart that popped up beside Mario, awning in the ride camera, acts all alike: all fixed, with tests where a
test can tell. Found on the way: Mario froze for good under the low stretches of the coaster, and one side of all its lights, bands and boards was inside out.
Searches with the compiled physics (156000 random runs in the park, 61000 in the big top; still world only, no moving objects) find no place any more that Mario cannot leave.

Art director: seats, cart, halos, camp fire, first look, yard, awning edges, stalls and keepers, Mount Boo's drapes and tips, horses, cobbles, alley, teacups: all done.

Where I did it differently:
- The plunge is steeper and waxed, but wax alone still let about 1 in 1400 random tries up. The boom closes it.
- One can now walk among the audience instead of being kept out: it is a better place than an invisible wall.
- The cannon stays a secret way to the nest (balloon of act 6), it is only turned away from the signal box and the balcony.
- Mount Boo got no nightcap: the MOUNT BOO sign with its lamps sits on the head, both together were a muddle.
- Of the stalls only DUCKS can be played; the others have their own goods and a keeper.

## The second critic

| Finding | What was done |
|---|---|
| Chuckya can throw Mario out of the world | he stays within 800 of his place, some 700 short of the cliff; the keeper also catches Mario at an edge. Trial build with Chuckya living right at the cliff, 136 times wriggled free or thrown there: 4 falls without the keeper, none with it |
| the gondola's roof cuts off the leap | parasol higher and without collision, plank 90 longer |
| Mario hidden during the leap | own camera, see `bhvMncWheel` |
| Fly Guy hits the wheel's rider | gone from there; the others stay asleep while the gondola passes the west side, a full turn costs no health |
| Mario slides out of the cart on the plunge | `cart_lift` |
| duck 1-up lost after a visit to the big top | counted anew each time |
| cannon's sign covered | posts and flags moved |
| dark flat firs, hard beams, lattice, lamp globes | `spruce`, `beam_planes`, `cut`, `globe` |
| six Boos in act 5 trail Mario as a clump | four in the lot, wider apart |
| no hint at the back lot | in the start sign (216) |
| the tower hides Mario on the slide | `bhvMncSlideView` |

Found on the way: the board under the slide's foot stood across the slide; the chain and the rolling of the cart cut each other off, the bell and the striker's
pad had sounds that nobody could hear; a throw from the teacups could pass between the coins (now 25 of 26 throws get one without steering); a bench stood end-on
before the cannon's ramp; a Fly Guy pestered whoever climbed the pier's mast.

## What is left

1. Star exit and death need castle area 6 from the other branch; try both after the merge.
2. Area 1 has 32300 visible and 8140 collision triangles and 300 objects, area 2 5080, 2240 and 52. The guideline is 9000, 5000 and 250. It costs under 5 ms of
   processor time a frame on this Mac and runs at the same pace in the harness as Bob-omb Battlefield (660 frames in 27.4 and 27.7 s against 27.8 and 28.1 s, both held at 30 frames a second; game logic alone about 0.7 ms a frame against 0.3); other machines were not
   tried. If it has to shrink, start with trestle, arch, stall goods and the pools of light.
3. Nobody has listened to the music or the machines' sounds, they were only chosen and sorted by reading the code; the harness plays no sound. Volumes may need a hand.
4. In the lowest eighth of the wheel's way up, a brace of its frame passes in front of the camera for a moment, and the rim crosses the upper corner at the top.
5. Nobody has played it with a real controller. Boarding the runaway cart in act 4 is timed for a player who waits for it; that may want tuning.
6. `star0_giant_wheel`, `leap_*` and `pass_act1` depend on fixed waits, because the wheel counts from the start of the level.
7. `floors.py` still lists 37 sample points at a foot of the wheel and at the edge of Mount Boo, off by 20-150 units. Harmless when tried.

Shared changes made for this course: `hold_camera` in `src/game/camera.*`, harness values `star0`..`star6` and `yaw`.
