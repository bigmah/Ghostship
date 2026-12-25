# 18 Sweet, Sweet Summit (`sss`)

A birthday cake as big as a mountain on a china plate, floating in a candy-floss sky. State: **playable from start to end**, all six stars and the one for 100 coins can be won, everything moves.

## Files

| File | What |
|---|---|
| `build.py` | materials, sky, script. `blender -b --python-exit-code 1 --python expansion/levels/sss/build.py` (append `-- fast` while working, `-- fast stats` for triangles per part) |
| `candy.py` | every texture and the sky, all computed, nothing from the ROM |
| `shapes.py` | piping, drips, berries, lollipops, ramps round an axis |
| `world.py` | area 1. All measures are constants at the top (`TIERS`, `RAMP1..3`, `STEPS`, `RIVER`, `HOUSE`, `LOST_CONE`, `WARP_A`, `JAW_HOLE` ...); `C(radius, angle, y)` is a point round the cake |
| `slide.py` | area 2. `ROUTE` and `CHUTE` are the track, heights follow from the slopes, `BUMPERS` |
| `paths.py` | the ways of the rafts and of the jawbreaker, written into `sss_assets.inc.c` as tables. Speed of the river: `speed(d)` |
| `machines.py` | models of the moving things, each round (0, 0, 0) with its collision |
| `boss.py` | the burnt sandwich biscuit, three bodies (one per bath) and its foot |
| `objects.py` | everything placed in area 1 (area 2: `place` in `slide.py`) |
| `levels/sss/{script,behaviors,objects}.c`, `objects.h` | by hand. `sss_assets.inc.c/.h` and `sss_skybox.c` are generated |
| `src/port/text/sss.inc.h` | names and dialogs 204-215 |

## Map of area 1

x to the right (east), z towards the viewer (south). The cake's axis is (0, -2300); angles round it count from south (0) over east (90). `r` = distance from that axis.

```
                     teacup (900,-6450)
   bully arena   ______________________   gingerbread house (4000,-4100)
 (-4150,-4550)  /   4 tiers, candles   \      its door looks away from the cake
        \      |   CAKE axis (0,-2300)  |
 bluffs  river  \__ missing slice, S __/        Ice Cream Peak (5350,700)
 (-6700,0) |       ramp 1 goes up E          small scoops (6490,2107) (6743,-275) (3900,2350)
     bridge (-4500,520)      |
           |   doughnut      |           slice of cake with a fork (1700..3400,3700)
        jelly (-1450,3650)   |
 Swiss roll   LOLLY WOOD     |              cannon (2850,5450)
 (-4589,5751) (-2700,4900)  START (0,6550) y 492, looks north
```

- **Plate** r 7650 round (0, 0); the rim is walkable, an unseen wall (`rim_guard`, 7810) means only a jump leads over it. Death plane y -3400.
- **Cake tiers** (top, outer radius, collision 40 wider): T1 820 / 2700, T2 1540 / 2050, T3 2220 / 1450, T4 2820 / 900. In the middle of T4 a rosette. The crown hangs on two canes at y 3620
  (lower, it stopped the jumps from candle to candle).
- **Missing slice**, angles -22.5..22.5: three steps, each a slice with its own icing: y 275 (7.5..22.5 deg), 548 (-7.5..7.5), 820 (-22.5..-7.5). A coin over each. The small arch at the first is where the slide throws Mario out.
- **Ramps** (wafers): 1 outside T1, 30-90 deg, r 2740-3240, y 0-820, level at 410 near 60 deg with a biscuit to step aside; 2 on T1, 195-270 deg, r 2090-2490, 820-1540, with a candy cane
  at its upper end (r 2290, 288 deg), a pole that saves the ramp;
  3 on T2, 60-142 deg, r 1490-1850, 1540-2220. From T3 to T4: sugar cubes at 296 deg (2424) and 314 deg (2628), or the jelly at 238 deg.
- **River** `RIVER` in `world.py`, 12000 long, 1120-1400 wide, from the lake (y 60) to the edge of the plate (y -320); `river_at(d)` gives point and yaw. It is SURFACE_BURNING.
  A full long jump just clears it at its narrowest places; otherwise bridge (its middle is 235 higher than its ends) or rafts. **Swiss roll**: tunnel from (-4880,4800), yaw 17, 1990 long, inner radius 770,
  outer 1050 round y -200. Two ledges, top -160, 720 long (`LEDGES`): 600 behind the mouth on the left a rest with two coins and a heart, 1370 behind it on the right the star under its glass dome (`STAR3`). Both mouths have a fanlight of sugar glass,
  lower edge y 215 (`PANE_Y`), high enough to jump below it. The solid roof is higher at the sides than the one that is drawn, so that a burnt Mario doesn't bump his head beside a ledge.
- **Along the river**: a wafer pier upstream, (-5287, 95, -1534), with a crumb path from the west road (`PIER_PATH`) and a second sign; five arches of candy cane with the sugar bells, `BELLS` = distance down the river: (-5201, -702), (-4722, 12), (-4604, 1434), (-5303, 2575),
  (-5262, 3692); a last pier behind the Swiss roll, (-3962, -205, 6830), with a railing on the side of the fudge fall. A cookie holds for some 1100 units: from the pier to the roll one hops four times, from the first ledge to the last pier once.
- **Bluffs**: tops y 278, 548, 904. **Ice Cream Peak**: sauce road from (3900,1240) y 190 round to y 860, then wafers y 1060, 1260, 1460, 1660, top 1900. From the sauce road two jumps
  to the scoops on cones (tops 890, 920). The third scoop fell down (3900, 2350), its cone lies at (2790, 2670).
- **Slice of cake** top 673, reached over the fork. **Lolly Wood**: 11 lollipops and 7 canes are poles; macarons (900, 1080, 960) are reached from pole tops.
- **House**: room 2 inside, its front wall is not drawn while Mario is in there (rooms, see `ROOMS` in script.c). The cane behind it leads to the roof and chimney.
- **Teacup**: water y 640 in 18 boxes (a round of slabs, so that nothing leaks round the foot), floor 302. In over the sugar cubes, out by jumping from the surface at the rim. The game has room for **20 water boxes** in all.
- **Fading warps** 0x14 (-650, 1500) and 0x15 (-448, 2220, -3261), marked by peppermint pictures.
- **Marshmallows** to climb at (1200, 1400), one, two and three high.

## Area 2, the icing slide

Start (biscuit) y 6500, track of 175 rings 620 apart, 1000 wide, end platform (-6400, -6115, 750), radius 1150. The track runs 340 into it and loses its bank on the last rings, so whoever arrives without steering ends on the biscuit or lies still just before it. Pink to ring 61, chocolate to 105, then a gap (270 wide, 300 down), mint to the end.
Short cut ("jam lane"): leaves on the left at rings 36-38, narrow, 1-up inside, joins at ring 56. Stick held forward: 40 s; careful: 65 s; `star6_slide` needs 50 s. Ten gumdrop bumpers, always with room to pass on both sides.
Falling off (y -8700) goes through node 0xF3 to the arch at the foot of the cake and costs no life. The gate at the bottom does the same.

## Stars

| # (index) | Star | Object | How |
|---|---|---|---|
| 1 (0) | TO THE TOP OF THE CAKE | `bhvStar` (0, 3050, -1710), act 1 only | climb: missing slice or ramp 1, ramp 2 (or the mints over the gap on T2), ramp 3, sugar cubes or jelly |
| 2 (1) | BLOW OUT THE CANDLES | five `bhvSssCandle`; the star flies to a `bhvCcStarMarker` (0, 3140, -2300), over the rosette and below the crown | all five dark at once, each stays dark for 20 s. Confetti, then the star. Every act |
| 3 (2) | HOT FUDGE RAPIDS | `bhvStar` (-5030, -54, 6383) below a glass dome on the second ledge inside the Swiss roll | get on at the pier, ride below all five sugar bells, hop over before a cookie breaks. When all bells have rung the dome lifts as Mario comes near; jump off at the ledge. Every act |
| 4 (3) | ICE CREAM PEAK RED COINS | `bhvHiddenRedCoinStar` (3960, 500, 1720) at the foot of the sauce road | lawn, sauce road x2, wafer 2, three small scoops, top. Every act |
| 5 (4) | THE BURNT BISCUIT BULLY | `bhvSssBully` (-4150, 240, -4550), act 5 only | three baths; the star appears 250 over the middle of the biscuit |
| 6 (5) | SLIP DOWN THE ICING SLIDE | `bhvStar`, area 2 (-6152, -5865, 636) | reach the bottom. Every act |

**What acts change.** 1: star 1, jawbreakers only every 11 s (later every 6 s). 1-4: two small bullies on the burnt biscuit. 5: the boss instead. 6: a ring of eight coins there, nobody guards it any more.

**Coins.** Area 1: 166 single yellow ones (174 in act 6), 6 formations, 8 red ones (16), 6 blue ones (30, switch at (-3120, 4420)), 5 for the first jump through the doughnut, enemies. Slide: 77.
**1-ups**: Swiss roll (-4611, 890, 5680), chimney, highest macaron, behind the bluffs, short cut of the slide. **Hearts**: before the arena, on T1 west, first ledge in the Swiss roll.
**Enemies** (23, 7 kinds): goomba triplet and 6 goombas, koopa, 2 bob-ombs, 4 piranha plants, up to 4 small bullies, 2 spindrifts, fly guy.
The koopa (-2850, 1000) leaves his shell, and one can ride it on the fudge.

## Machines (`levels/sss/objects.c`)

BB is the 2nd parameter byte, AA the first. Numbers one may want to change are `#define`s right above each machine.

| Behavior | Models | Places | What it does |
|---|---|---|---|
| `bhvSssRaft`, BB = place in the line | 0x35, cracked 0x3C, crumbs 0x3D | 19, 64 frames apart | drifts along `sss_raft_path` (1152 frames), dips and leans under Mario. Cracks after 2 s of standing, breaks after 4.2 s; recovers slowly while nobody stands on it. Goes over the edge and starts again in the spring. Carries Mario on while he jumps, so the next cookie is as far as it looks |
| `bhvSssMint`, BB 1 = other way round | 0x36 | (-295, 1476, -535), (295, 1476, -535) | turns and takes Mario with it, dips. Bridges the missing slice on T2 |
| `bhvSssCandle`, AA = star | 0x37, flame 0x38 | 5 on T4, r 610 at 36 + 72 i | goes out when Mario lands on top (hanging at the edge doesn't count), ticks for 20 s, faster at the end, sparks, lights up. Never lights up under Mario |
| `bhvSssJelly` | 0x39 | (-1677, 21, 4583) before the doughnut; T3 at 238 deg; (-5850, -10, 4380) at the Swiss roll | squash and stretch. Throws Mario about 540 high after a normal jump, 740 on the next bounce, 1100 after a ground pound |
| `bhvSssDoughnut` | none | the doughnut's hole | sparkles at each jump through, 5 coins for the first one |
| `bhvSssJawMaker`, BB = seconds | none | hole in the second tier, r 2086 at 187 deg | rumbles, then sends a `bhvSssJawbreaker` (0x3A, r 170): along T1 north (r 2540), down ramp 1 (r 2925), bursts in the meadow. Hurts 2. The outer third of the ramp and the biscuit beside it are safe |
| `bhvSssBumper` | 0x3B | slide, `BUMPERS` | throws Mario to the side and keeps 72 % of his speed, never back up |
| `bhvSssBully`, AA = star, with two `bhvSssBossFoot` | `MODEL_SSS_BOSS0..2`, `_FOOT` | arena | a burnt sandwich biscuit with the rules of the Big Bully. Climbs out of the fudge twice with a somersault, each time with more fudge on him, bigger and quicker, and drops 3 coins. Wakes up when Mario steps on the biscuit. Can't leave over the wafer. Boss music |
| `bhvSssBell`, BB = place in the row | 0x40, rung 0x41 (gold) | 5 over the river | rings when Mario passes below it (he crosses its plane over the river, no matter on what), an orange number says how many. Stays rung until the act starts again, also through the slide |
| `bhvSssDome`, AA = star | 0x42 | over star 3 | the star can't be touched before all bells have rung and Mario is within 1700; then the dome lifts and vanishes. Whoever stands beside it earlier hears a buzz and sees how many bells are missing |
| `bhvSssFudge` | bubbles 0x3F | one in area 1 | bubbles rise and burst near Mario, steam over the river (not in the roll, it hid the star), its sound. In the Swiss roll it also softens the fudge: a burnt Mario flies no higher than `TUNNEL_BOUNCE` allows, turns towards the stick and comes to rest over a ledge or cookie |
| `bhvSssLakitu` | none | one in area 1 | the camera, see below. Also switches off the welcome (204) once it was said: the game would say it at every landing until the course has a star, also after each slide |
| `bhvSssDebris`, `bhvSssBubble`, `bhvSssFlame` | shard 0x3E | made by the others | |

**Camera.** Radial round the cake: it stands outside and looks at the cake, so everything one climbs is on the outer side of things. `bhvSssLakitu` switches the area's mode to free roam where that is no
good: behind big things (table `sBigThings`, has to follow if something big moves), in the Swiss roll, on rafts, on top of the cake. In the arena the centre moves to the biscuit, so the bully is in front of it.

## Ids

Models 0x35-0x42 (`objects.h`). The boss came before that range was widened and uses four more: his bodies and foot take the slots of vanilla models which this level doesn't have, `MODEL_BULLY_BOSS` 0x57, `MODEL_METALLIC_BALL` 0x65, `MODEL_CHAIN_CHOMP` 0x66
and `MODEL_KOOPA_FLAG` 0x6A. So no Chain Chomp, no metal ball and no flag here. Dialogs: 204 first visit, 205 start, 206 foot of the cake, 207 candles, 208 bridge and pier (the same text on both), 209 ice cream, 210 arena, 211 slide door, 212 jelly, 213 house, 214 teacup, 215 top of the slide.
Warp nodes: area 1 0x0A start, 0x0B into the slide, 0x0C back, 0x14/0x15 fading; area 2 0x0A, 0x0B out, 0xF3 fell off. 0xF0/0xF1 in both areas.

## Tests

`tests/*.txt`, run each with `tools/harness/run.py`. All work with real input; `tp` only brings Mario near (and not even that in `pass1..6`).

- Whole acts: `pass1` ... `pass6`, from the start to the star of that act without a single `tp`. They are chained from the tests below, so when one of those changes, change these too. They depend on where the enemies walk: if one fails after a harmless change, look at the place first.
- Stars: `star1_top`, `star2_candles`, `star3_rapids`, `star4_red_coins`, `star5_bully`, `star6_slide`, `star7_hundred_coins` (96 coins are given, the rest is picked up).
- Things that once went wrong: `ledge` (Mario can't slip into the wall behind the star), `no_skip` (star 3 stays shut without the bells), `scoop_tops` (one fell into the small scoops), `rim_corner` (one fell past the rim beside the Swiss roll),
  `tunnel_slip` (a missed hop there is no death sentence), `ice_cream_foot`, `teacup_foot`, `lost_cone` (no wedge, no leak, solid),
  `slide_end` (five ways down without steering), `greeting` (welcome only once a visit).
- Machines: `bells` (ring, stay rung after the slide), `raft`, `mint`, `candle`, `jelly` (three heights), `jelly_cake` (T3 to T4), `jelly_roll` (1-up on the Swiss roll), `doughnut`, `jawbreaker`, `bumper`, `koopa_shell`.
- Ways: `ramp_cane`, `cake_steps`, `wafer_road`, `sugar_cubes`, `fork`, `ice_cream`, `ice_cream_cones`, `north_road` (house, teacup, arena), `bluffs`, `teacup`, `slide`, `slide_short_cut`, `last_pier`.
- Things: `warps` (all of them), `cannon`, `blue_coins`, `chimney`, `macaron`, `signs`.

Rafts, bells, candles and jellies are listed in reverse order by the harness (`bhvSssRaft 18` is the one with BB 0, `bhvSssBell:4` the first bell) until the area was left once; after that the other way round.
Star dance and death lead to castle rooms that belong to somebody else: the tests stop before that.

## Rules learned here

- The game takes the floor whose triangle has the highest *first* corner. A slope that dips into the lawn loses against the lawn and one walks through it: end solids above the ground (`lost_cone`). The kit sorts what can be sorted.
- Bodies that are steep but not upright don't stop Mario, he creeps into them. Everything round has an upright wall at its foot (`round_solid`, `cup_foot`), no ledge has less than 160 of air above it.
- The scattered things (`props` in `world.py`) come from one row of random numbers. A new keep-out moves all of them: run the tests again. What came later (bells, piers) is only compared with them; the build prints `props: something at ... is in the way`.
- Two solids that meet exactly leave a crack one can fall through. Below the seam between lawn, rim and roll lies a hidden strip (`rim_skirt`, `rim_corner*`), below the tiers another floor (`cake_under`).

## Where a review was not followed

- **The small bullies** stay the vanilla ones: Mario knows how they work, and the boss stands out more.
- **The clouds** are smaller than the review asked for, not bigger: a quarter of the sky's width fills the screen, and big ones hid the pink cake.

## Left to do

- Nobody has played it with a controller yet: difficulty (raft times, candle clock, the boss) is set by scripts and by eye, sounds were chosen by name and not heard.
- Whoever lets go of the stick on the slide may come to rest on its flat last ring, a few steps before the biscuit, and has to walk on.
- Area 1 has about 48000 visible and 11500 collision triangles, far over the design's 9000/5000. Measured: 6.0 ms of CPU a frame at the start, up to 9.3 at the pier and in Lolly Wood (Bob-omb Battlefield, same way: 1.4) of 33. No problem on this Mac, but don't add much.
- At the foot of some gumdrops and pieces of chocolate a thin edge that dips into the ground is not solid (same reason as the first rule).
