# 18 Sweet, Sweet Summit (`sss`)

A birthday cake as big as a mountain on a china plate, floating in a candy-floss sky. State: **playable from start to end**, all six stars and the one for 100 coins can be won, everything moves.

## Files

| File | What |
|---|---|
| `build.py` | materials, sky, script. `blender -b --python-exit-code 1 --python expansion/levels/sss/build.py` (append `-- fast` while working, `-- fast stats` for triangles per part) |
| `candy.py` | every texture and the sky, all computed, nothing from the ROM |
| `shapes.py` | piping, drips, berries, lollipops, ramps round an axis |
| `world.py` | area 1. All measures are constants at the top (`TIERS`, `RAMP1..3`, `RIVER`, `HOUSE`, `JELLY3`, `JAW_HOLE` ...); `C(radius, angle, y)` is a point round the cake |
| `slide.py` | area 2. `ROUTE` and `CHUTE` are the track, heights follow from the slopes, `BUMPERS` |
| `paths.py` | the ways of the rafts and of the jawbreaker, written into `sss_assets.inc.c` as tables. Speed of the river: `speed(d)` |
| `machines.py` | models of the moving things, each round (0, 0, 0) with its collision |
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
- **Cake tiers** (top, outer radius, collision 40 wider): T1 820 / 2700, T2 1540 / 2050, T3 2220 / 1450, T4 2820 / 900. In the middle of T4 a rosette, top 2925.
- **Missing slice**, angles -22.5..22.5: steps y 275 (15 deg), 548 (0), 820 (-15). The hole with bars in its back wall is where the slide throws Mario out.
- **Ramps** (wafers): 1 outside T1, 30-90 deg, r 2740-3240, y 0-820, level at 410 near 60 deg with a biscuit to step aside; 2 on T1, 195-270 deg, r 2090-2490, 820-1540;
  3 on T2, 60-142 deg, r 1490-1850, 1540-2220. From T3 to T4: sugar cubes at 296 deg (2424) and 314 deg (2628), or the jelly at 238 deg.
- **River** `RIVER` in `world.py`, 12000 long, 1120-1400 wide, from the lake (y 60) to the edge of the plate (y -320); `river_at(d)` gives point and yaw. It is SURFACE_BURNING.
  A full long jump just clears it at its narrowest places; otherwise bridge or rafts. **Swiss roll**: tunnel from (-4880,4800), yaw 17, 1990 long, inner radius 700 round y -200.
- **Bluffs**: tops y 278, 548, 904. **Ice Cream Peak**: sauce road from (3900,1240) y 190 round to y 860, then wafers y 1060, 1260, 1460, 1660, top 1900. From the sauce road two jumps
  to the scoops on cones (tops 890, 920).
- **Slice of cake** top 673, reached over the fork. **Lolly Wood**: 11 lollipops and 7 canes are poles; macarons (900, 1080, 960) are reached from pole tops.
- **House**: room 2 inside, its front wall is not drawn while Mario is in there (rooms, see `ROOMS` in script.c). The cane behind it leads to the roof and chimney.
- **Teacup**: water box y 640, floor 302. In over the sugar cubes, out by jumping from the surface at the rim.
- **Fading warps** 0x14 (-650, 1500) and 0x15 (-421, 2220, -3456), marked by peppermint pictures.

## Area 2, the icing slide

Start (biscuit) y 6500, track of 175 rings 620 apart, 1000 wide, end platform (-6400, -6115, 750), radius 1150. Pink to ring 61, chocolate to 105, then a gap (270 wide, 300 down), mint to the end.
Short cut ("jam lane"): leaves on the left at rings 36-38, narrow, 1-up inside, joins at ring 56. Stick held forward: 40 s; careful: 65 s; `star6_slide` needs 50 s. Ten gumdrop bumpers, always with room to pass on both sides.
Falling off (y -7000) goes through node 0xF3 to the arch at the foot of the cake and costs no life. The gate at the bottom does the same.

## Stars

| # (index) | Star | Object | How |
|---|---|---|---|
| 1 (0) | TO THE TOP OF THE CAKE | `bhvStar` (0, 3140, -2300), act 1 only | climb: missing slice or ramp 1, ramp 2 (or the mints over the gap on T2), ramp 3, sugar cubes or jelly |
| 2 (1) | BLOW OUT THE CANDLES | five `bhvSssCandle`; the star flies to a `bhvCcStarMarker`: over the rosette, in act 1 in front of it (star 1 is there) | all five dark at once, each stays dark for 20 s. Every act |
| 3 (2) | HOT FUDGE RAPIDS | `bhvStar` (-5000, 60, 6186) on a ledge at the right-hand wall inside the Swiss roll | ride the cookies down the river, hop over before one breaks, jump off at the ledge. Every act |
| 4 (3) | ICE CREAM PEAK RED COINS | `bhvHiddenRedCoinStar` (4650, 550, 1700) at the foot of the sauce road | lawn, sauce road x2, wafer 2, three small scoops, top. Every act |
| 5 (4) | THE BURNT BISCUIT BULLY | `bhvSssBully` (-4150, 240, -4550), act 5 only | three baths; the star appears 250 over the middle of the biscuit |
| 6 (5) | SLIP DOWN THE ICING SLIDE | `bhvStar`, area 2 (-6152, -5865, 636) | reach the bottom. Every act |

**What acts change.** 1: star 1, jawbreakers only every 11 s (later every 6 s). 1-4: two small bullies on the burnt biscuit. 5: the boss instead. 6: a ring of eight coins there, nobody guards it any more.

**Coins.** Area 1: 161 single yellow ones (169 in act 6), 6 formations, 8 red ones (16), 6 blue ones (30, switch at (-3120, 4420)), 5 for the first jump through the doughnut, enemies. Slide: 77.
**1-ups**: Swiss roll (-4611, 890, 5680), chimney, highest macaron, behind the bluffs, short cut of the slide. **Hearts**: before the arena, on T1 west.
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
| `bhvSssBully`, AA = star | `MODEL_BULLY_BOSS` | arena | vanilla Big Bully who climbs out of the fudge twice, a bit bigger and quicker each time, and drops 3 coins. Wakes up when Mario steps on the biscuit. Can't leave over the wafer. Boss music |
| `bhvSssFudge` | bubbles 0x3F | one in area 1 | bubbles rise and burst near Mario, sound of the river |
| `bhvSssLakitu` | none | one in area 1 | the camera, see below |
| `bhvSssDebris`, `bhvSssBubble`, `bhvSssFlame` | shard 0x3E | made by the others | |

**Camera.** Radial round the cake: it stands outside and looks at the cake, so everything one climbs is on the outer side of things. `bhvSssLakitu` switches the area's mode to free roam where that is no
good: behind big things (table `sBigThings`, has to follow if something big moves), in the Swiss roll, on rafts, on top of the cake. In the arena the centre moves to the biscuit, so the bully is in front of it.

## Ids

Models 0x35-0x3F (`objects.h`). Dialogs: 204 first visit, 205 start, 206 foot of the cake, 207 candles, 208 bridge, 209 ice cream, 210 arena, 211 slide door, 212 jelly, 213 house, 214 teacup, 215 top of the slide.
Warp nodes: area 1 0x0A start, 0x0B into the slide, 0x0C back, 0x14/0x15 fading; area 2 0x0A, 0x0B out, 0xF3 fell off. 0xF0/0xF1 in both areas.

## Tests

`tests/*.txt`, run each with `tools/harness/run.py`. All work with real input; `tp` only brings Mario near.

- Stars: `star1_top`, `star2_candles`, `star3_rapids`, `star4_red_coins`, `star5_bully`, `star6_slide`, `star7_hundred_coins` (96 coins are given, the rest is picked up).
- Machines: `raft`, `mint`, `candle`, `jelly` (three heights), `jelly_cake` (T3 to T4), `jelly_roll` (1-up on the Swiss roll), `doughnut`, `jawbreaker`, `bumper`, `koopa_shell`.
- Ways: `cake_steps`, `wafer_road`, `sugar_cubes`, `fork`, `ice_cream`, `ice_cream_cones`, `north_road` (house, teacup, arena), `bluffs`, `teacup`, `slide`, `slide_short_cut`.
- Things: `warps` (all of them), `cannon`, `blue_coins`, `chimney`, `macaron`, `signs`.

Rafts, candles and jellies are listed in reverse order by the harness (`bhvSssRaft 18` is the one with BB 0).
Star dance and death lead to castle rooms that belong to somebody else: the tests stop before that.

## Left to do

- Nobody has played it with a controller yet: difficulty (raft times, candle clock, the boss) is set by scripts and by eye, sounds were chosen by name and not heard.
- Area 1 has about 29000 visible and 10300 collision triangles, well over the design's 9000/5000. Measured 4.6 ms of CPU a frame with everything moving (Bob-omb Battlefield: 1.3): no problem on this Mac, but don't add much.
