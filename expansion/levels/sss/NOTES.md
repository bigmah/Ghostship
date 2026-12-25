# 18 Sweet, Sweet Summit (`sss`)

A birthday cake as big as a mountain on a china plate, floating in a candy-floss sky. State of this file: **the world is finished, nothing in it moves yet**
(first step of the level). Machines, enemies and stars come next; their places are listed below.

## Files

| File | What |
|---|---|
| `build.py` | materials, sky, script. `blender -b --python-exit-code 1 --python expansion/levels/sss/build.py` (append `-- fast` while working, `-- fast stats` for triangles per part) |
| `candy.py` | every texture and the sky, all computed, nothing from the ROM |
| `shapes.py` | piping, drips, berries, lollipops, ramps round an axis |
| `world.py` | area 1. All measures are constants at the top (`TIERS`, `RAMP1..3`, `RIVER`, `HOUSE` ...); `C(radius, angle, y)` is a point round the cake |
| `slide.py` | area 2. `ROUTE` and `CHUTE` are the track, heights follow from the slopes |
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
- **Cake tiers** (top, outer radius, collision 40 wider): T1 820 / 2700, T2 1540 / 2050, T3 2220 / 1450, T4 2820 / 900.
- **Missing slice**, angles -22.5..22.5: steps y 275 (15 deg), 548 (0), 820 (-15). The hole with bars in its back wall is where the slide throws Mario out.
- **Ramps** (wafers): 1 outside T1, 30-90 deg, r 2740-3240, y 0-820, level at 410 near 60 deg with a biscuit to step aside; 2 on T1, 195-270 deg, r 2090-2490, 820-1540;
  3 on T2, 60-142 deg, r 1490-1850, 1540-2220. From T3 to T4: sugar cubes at 296 deg (2424) and 314 deg (2628).
- **T1 north** (100-195 deg) is a wide open ring, r 2090-2740: the place for the rolling jawbreaker.
- **River** `RIVER` in `world.py`, 12000 long, 1120-1400 wide, from the lake (y 60) to the edge of the plate (y -320); `river_at(d)` gives point and yaw. It is SURFACE_BURNING.
  A full long jump just clears it at its narrowest places; otherwise bridge or rafts. **Swiss roll**: tunnel from (-4880,4800), yaw 17, 1990 long, inner radius 700 round y -200.
- **Bluffs**: tops y 278, 548, 904. **Ice Cream Peak**: sauce road from (3900,1240) y 190 round to y 860, then wafers y 1060, 1260, 1460, 1660, top 1900. From the sauce road two jumps
  to the scoops on cones (tops 890, 920).
- **Slice of cake** top 673, reached over the fork. **Lolly Wood**: 11 lollipops and 7 canes are poles; macarons (900, 1080, 960) are reached from pole tops.
- **House**: room 2 inside, its front wall is not drawn while Mario is in there (rooms, see `ROOMS` in script.c). The cane behind it leads to the roof and chimney.
- **Teacup**: water box y 640, floor 302. In over the sugar cubes, out by jumping from the surface at the rim.
- **Fading warps** 0x14 (-650, 1500) and 0x15 (-421, 2220, -3456), marked by peppermint pictures.

**Camera.** Radial round the cake: it stands outside and looks at the cake, so everything one climbs is on the outer side of things. Behind big things that would put it inside them;
`bhvSssLakitu` (one object) switches the area's mode to free roam there and in the Swiss roll. Its table `sBigThings` in `objects.c` has to follow if something big moves.

## Area 2, the icing slide

Start (biscuit) y 6500, track of 175 rings 620 apart, 1000 wide, end platform (-6400, -6115, 750), radius 1150. Pink to ring 61, chocolate to 105, then a gap (270 wide, 300 down), mint to the end.
Short cut ("jam lane"): leaves on the left at rings 36-38, narrow, 1-up inside, joins at ring 56. Stick held forward: 40 s; careful: 65 s. Falling off (y -7000) goes through node 0xF3 to the arch at the
foot of the cake and costs no life. The gate at the bottom does the same.

## Stars (places are ready, no star object is placed)

| # | Star | Place | Meant to work |
|---|---|---|---|
| 1 (0) | TO THE TOP OF THE CAKE | (0, 3120, -2300), rosette in the middle of T4 | plain star, only in act 1 |
| 2 (1) | BLOW OUT THE CANDLES | same place, appears | all five candles dark at once |
| 3 (2) | HOT FUDGE RAPIDS | (-5000, 60, 6186), ledge (top -160) on the right-hand wall inside the Swiss roll | plain star; rafts lead past it |
| 4 (3) | ICE CREAM PEAK RED COINS | marker at (4650, 550, 1700), foot of the sauce road | 8 red coins are placed: lawn, sauce road x2, wafer 2, three small scoops, top |
| 5 (4) | THE BURNT BISCUIT BULLY | arena (-4150, 238, -4550), radius 975; star back on the shore, e.g. (-2450, 420, -5050) | see below |
| 6 (5) | SLIP DOWN THE ICING SLIDE | area 2, middle of the end platform (-6400, -5865, 750), inside the ring of coins | plain star |

100 coins: 161 single yellow coins + 6 formations + 30 from blue coins in area 1, 77 more in the slide.

**Big Bully.** `MODEL_BULLY_BOSS`, `bhvBigBully` (group 3 is loaded). He dies on SURFACE_BURNING, which is all round the biscuit. His star goes to an object `bhvCcStarMarker` with the same star
index in its parameters (0x04000000). After his death the vanilla code also spawns the bridge of Lethal Lava Land at (0, 154, -5631) with a model this course does not load: that has to be
switched off for this level.

## Machines: where, how big, how it was meant

All stand still now as `bhvSssSolid` (parameter byte 2 = collision, `enum SssSolid`), so every route can be walked today.

| Machine | Model id | Size | Places | Plan |
|---|---|---|---|---|
| Cookie raft | `MODEL_SSS_RAFT` 0x35 | r 215, 52 high | 17, every 700 along the river from d = 520 | drift along `river_at` at about 12 units a frame, turn slowly, dip 15 under Mario, crumble after ~4 s of standing, come back at the spring. 700 apart is a comfortable jump also while drifting |
| Peppermint disc | 0x36 | r 235, 64 high | (-295, 1476, -535), (295, 1476, -535) | turn, opposite ways, ~1 degree a frame; bridge the missing slice on T2 |
| Candle | 0x37 | r 128, 280 high | 5 on T4, r 610 at 36 + 72 i | flame goes out when Mario lands on it, relights after ~12 s, ticking |
| Flame | 0x38 (`bhvSssFlame`) | 232 high | 318 above each candle's foot | flickers already |
| Jelly | 0x39 | r 212, 200 high | (-1677, 21, 4583) before the doughnut, (-1030, 2220, -2944) on T3 as a short way to T4, (-6250, 2, 3300) far bank, for the 1-up on the Swiss roll | squash and stretch; launch speed grows with the landing speed. The doughnut's hole (coins in it) is centred at about y 690, the hole is about 790 across |
| Jawbreaker | 0x3A | sphere r 200, lit | not placed | rolls along T1 north (r 2415, 195 to 100 deg) and down ramp 1; no collision model |
| Gumdrop bumper | 0x3B | r 150 | 10 on the slide (`BUMPERS`) | wobbles and pushes Mario to the side |

Enemies were planned at: meadow (0, 3500) and T1 (goombas), Lolly Wood (piranha plants), shore (-3200, -1800) and in front of the arena (small bullies), round the house (anything sleepy). Hearts are at
(-2250, -4560) before the arena and on T1 west.

## Ids

Models 0x35-0x3B. Dialogs: 204 first visit, 205 start, 206 foot of the cake, 207 candles, 208 bridge, 209 ice cream, 210 arena, 211 slide door, 212 jelly, 213 house, 214 teacup, 215 top of the slide.
Warp nodes: area 1 0x0A start, 0x0B into the slide, 0x0C back, 0x14/0x15 fading; area 2 0x0A, 0x0B out, 0xF3 fell off. 0xF0/0xF1 in both areas.

## Tests

`tests/*.txt`, run each with `tools/harness/run.py`. Routes: `cake_steps`, `wafer_road`, `sugar_cubes`, `fork`, `ice_cream`, `ice_cream_cones`, `north_road` (house, teacup, arena), `bluffs`, `teacup`, `swiss_roll`
(**uses the standing rafts, needs changing when they drift**), `slide`, `slide_short_cut`. Things: `warps` (all of them), `cannon`, `blue_coins`, `chimney` and `macaron` (1-ups).

## Left to do

Machines, enemies, stars, the bully; then star and act tests. Sounds for the machines. 1-up on the Swiss roll (-4611, 890, 5680) waits for a working jelly (or the cannon).
Size: area 1 has about 29000 visible and 10300 collision triangles, well over the design's 9000/5000. Measured 6.4 ms of CPU a frame against 1.3 in Bob-omb Battlefield: no problem on this Mac, but don't add much.
