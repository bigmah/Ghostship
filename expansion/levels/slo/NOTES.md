# 20 Starlight Orrery (`slo`): notes for whoever continues

State: **the world is finished, nothing moves yet.** Area 1 (the orrery) and area 2 (inside the sun) are built, lit, signed and
filled with coins; every machine stands at rest, solid, where it will move; all warps work. Missing: moving machines, enemies, all
six stars, the 100-coin star's check, meteors, cannon (optional). See "What is left".

## Files

| File | What |
|---|---|
| `expansion/levels/slo/plan.py` | **All positions.** Change them here. `python3 plan.py [map.png]` checks every jump and draws the top view |
| `build.py` (area 1), `core.py` (area 2), `things.py` (objects, machine models, gravity zones, warps, signs, coins), `shapes.py`, `art.py` (own textures) | the model; `blender -b --python expansion/levels/slo/build.py` (3 s), then `tools/harness/build.sh` |
| `levels/slo/script.c` | areas, warps, models, music; edit by hand |
| `levels/slo/slo_objects.h/.c`, `slo_behaviors.c` | model ids and `bhvSloFixture`; custom objects go here |
| `levels/slo/slo_assets.*`, `slo_skybox.c` | generated, don't edit |
| `src/port/text/slo.inc.h` | dialogs, star names |
| `tests/routes.py` | writes `tests/*.txt` from places in plan.py; run it after moving anything |

## Map

`P(angle, r, y)`: angle clockwise from above, **0 = south = +z = balcony = VI on the dial, 90 = east = +x, 180 = north, 270 = west**. All round the axis x = z = 0.
`on(planet, lx, lz, y)` in `routes.py`/`build.py`: place on a planet, +lz points away from the axis.

| Place | Where | Height |
|---|---|---|
| Balcony (start) | (0, 800, 6200) R 1250; stairs north to the dial, stairs west to the star chart | 800 |
| Dial with the hours | r 2350-3150, railing outside | 0 |
| Toothed ring (machine) | r 1150-2170, teeth to 2320 | 150 |
| Hub | r 1500 | 800 |
| Sun | centre (0, 2100, 0) R 900, face to +z | |
| Sun rays | 12 steps, start 322 deg, +32 deg and +172 each | 972 ... 2864 |
| Crown | R 620, hole R 190 = way into the sun | 3010 |
| Mast (hub of the mobile) | (0, 3700, 0) | 3700 |
| Moss planet | 60 deg r 5300 R 1060 | 150 at the rim |
| Ringed planet | 120 deg r 5450 R 910; two rings of arcs r 1225-1625 and 1815-2275 round it at y 520, tilted 7 deg | 700 / 960 / 1220 |
| Ice planet | 180 deg r 5300 R 1060, lake 505, chute to the dial at 165 deg | 300 |
| Moon | 240 deg r 5300 R 1260 | 1000, plateau 1130 |
| Desert planet | 300 deg r 5300 R 1060, mesas 640 / 830 / 1030 | 450 |
| Star chart | 330 deg r 5300 R 950 = (-2650, 350, 4590) | 350 |
| Stepping stones | moss-ringed, ringed-dock, two ice floes, three little moons: `ROCKS` | |
| Golden crescent | (-4824, 1680, 1804) R 260 | 1680 |
| Comet dock | (2350, 1350, -4070) R 360 | 1350 |
| Lookout | (2350, 1350, 4070) R 330, **only the mobile gets there** | 1350 |
| Secret planet with the rose | (6541, 240, 5118) R 420, long jump from the moss planet | 240 |
| Far violet world | (-6300, 2200, -6300) R 520, **only the comet gets there** | 2200 |
| Great wheel (second chance) | r 4450-5650, gears under the planets, six spokes to a ring r 400-820, net from the dial (r 3120-4490) | -1100 |
| Ways up from the wheel | two ramps to the dial (feet at 75 and 285 deg), poles beside moss, ice, desert | |
| Death plane | | -4300 |

Area 2 is a round room, R 1900, y 0; molten pool r < 640. Up along the wall: ledges 230 / 440, gear 620, ledge 800, pistons 900 / 1000 / 1060,
ledges 1130 / 1330, catwalk (72-116 deg), gear 1510, ledge 1690, bridge at 227 deg, deck round the heart 1980, three cogs, cap 2610.

**Low gravity** (60 %): `bhvCcGravityZone` cylinders, param `0xAABB00DD` = gravity in percent, radius / 50, height / 200 * 2. Mario keeps the gravity of the place he
took off from until he lands. One zone per planet, rock, dock, lookout, crescent; the brass is normal. Measured: single jump 500 high (309), long jump
2224 far (1191). Fall damage follows gravity. Dial to net, over the railing: two wedges.

**Camera**: area 1 radial, stands about 1000 outside Mario; area 2 outward radial. Nothing tall should stand outside a route.

## Warps

| Node | Area | What |
|---|---|---|
| 0x0A | 1 | start (0, 1800, 6560) |
| 0x0B | 1 | back from the sun, on the hub |
| 0x0C | 1 | crown hole -> area 2 node 0x0A |
| 0x20 <-> 0x21 | 1 | fading: telescope eyepiece (-757, 800, 6250) <-> big crater of the moon (-4208, 1138, -2811) |
| 0x0A | 2 | arrival (0, 1300, -1220) |
| 0x0D | 2 | brass funnel (0, 0, 1500) -> area 1 node 0x0B |
| 0xF0 / 0xF1 | both | LEVEL_CASTLE area 5 node 0x32 / 0x64 (as in DESIGN.md; those rooms are not in this branch, so leaving or dying crashes here) |

## Models and objects

`bhvSloFixture`: a machine at rest, solid. Second byte of the param picks the collision: 0 gear ring, 1 gear steps, 2 mobile, 3 comet, 4 star switch
(low byte = order 0-4), 5 core gear, 6 core piston, 7 core pendulum, 8 core wheel. **Replace it by the moving object at the same place** (lines marked in `things.py`/`core.py`).

| Id | Model | Origin and size |
|---|---|---|
| 0x03 GEAR_RING | toothed ring | axis, y 0 |
| 0x04 GEAR_STEPS | three steps on the ring, tops 330 / 500 / 660 at -30 ... 30 deg; placed in acts 2-6 | axis, y 0 |
| 0x05 MOBILE | three arms with hanging planets, r 3700, tops at y 1550, R 330 | mast (0, 3700, 0) |
| 0x06 COMET | deck z 300 ... -760 | middle of the deck; parked at (2695, 1344, -4668) yaw 240, act 3 only |
| 0x07 / 0x08 STAR_SWITCH / _ON | dark / lit | on the floor |
| 0x09 LIGHT_LINE | 100 long along +z, no collision; scale z | start of the line |
| 0x0A METEOR | no collision, not placed yet | middle |
| 0x0B CORE_GEAR, 0x0C CORE_PISTON, 0x0D CORE_PENDULUM | | gear: top; piston: top; pendulum: hook |
| 0x0E CORE_WHEEL | ring r 830-1070, not placed yet: meant to turn round the heart's deck at y 1980 | axis |

Free: 0x0F-0x16, 0x35-0x53. Dialogs: 228 balcony, 229 moss, 230 chart, 231 dock, 232 ringed, 233 dial, 234 moon, 235 wheel, 236 core, 237 ice; **238, 239 free**.

Coins that count: 163 in area 1 (117 yellow, 8 red, 6 blue), 20 in area 2, the same in every act. Blue coin switch on the ice lake, its coins down the chute.
1-ups: tip of the telescope (stool, barrel), secret planet, lookout, ring under the hub (0, -1040, -640), area 2 at P(20, 1780). All but the lookout's are picked up in `tests/one_ups.txt`.

## Stars: places are built, objects are missing

| # | Name | Place | Idea |
|---|---|---|---|
| 1 | REACH THE BRASS SUN | crown, about (0, 3260, -400) | arm, hub, twelve rays, crown. Walkable today |
| 2 | HOP ACROSS THE MOON | crescent, about (-4824, 1930, 1804) | ice, floes, moon, three little moons, crescent. Walkable today |
| 3 | RIDE THE COMET'S TAIL | far world, about (-6300, 2520, -6300) | board the comet at the dock, jump off as it passes |
| 4 | RED COINS ROUND THE RINGS | star at the ringed summit, about (4720, 1470, -2725) | all eight lie on the ring arcs and can be collected; put `bhvHiddenRedCoinStar` there. Without it the red coin counter stays 0 |
| 5 | DRAW THE CONSTELLATION | above the chart, about (-2650, 650, 4590) | step on five switches in order (low byte 0-4, a five-pointed star); draw a light line from each to the next |
| 6 | CLOCKWORK AT THE CORE | area 2 above the cap, about (0, 2860, 0) | climb |

## Planned machines (sizes fit the world by calculation; **motion is not tested**)

- **Toothed ring + steps**: tick of 30 deg, pause, then on. Turn it back and forth: the steps must not pass under the arms at 120 and 240 deg (underside about 530).
- **Mobile**: one turn in about 60 s = 12.9 units per frame at the planets. They pass the moon's plateau (boarding), the lookout and the dock. Parked at yaw 210.
- **Comet** (act 3): from the dock on a loop of r about 6500, about 30 s, past the far world and back.
- **Meteors**: anywhere over the dial and the wheel, with a shadow first.
- **Area 2**: gears turn at (273 deg, r 1500, y 620) and (179, 1490, 1510); pistons at 347 / 359 / 13 deg, r 1640, rise and sink round tops 900 / 1000 / 1060;
  pendulum on (1646, 2460, -115) swings +-28 deg across the catwalk (parked at roll -28); core wheel round the deck.
- Moving floors need published velocities so that Mario rides along. A cannon would fit on the balcony.

## Tests

`python3 expansion/levels/slo/tests/routes.py`, then `for t in expansion/levels/slo/tests/*.txt; do tools/harness/run.py $t --timeout 100 --out /tmp/slo; done`. All 18 pass:
walks to every landmark (`moss_and_rings`, `rings_to_comet_dock`, `ice_moon_crescent`, `great_wheel`, `poles`, `ice_chute`, `core_climb_1`, `core_climb_2`), warps (`warp_into_the_sun`,
`warp_out_of_the_sun`, `warp_telescope_to_moon` which also walks desert, chart and balcony, `warp_moon_to_telescope_and_net`), `low_gravity`, `signs`, `red_coins`, `blue_coins`, `one_ups`, `secret_planet`.
`god on` pins the lives at 99: test 1-ups without it.

## Budget

Area 1: 24.8k triangles to draw, 11.0k collision (68.8 % of the surface pool), 185 objects. Area 2: 4.8k, 1.9k, 29 objects. Area 1 is **over** the
guideline of about 9000 / 5000. It runs at full speed on the Mac (400 frames take as long as in `bob` and `ttc`), but moving machines add their
collision every frame (mobile 588, ring 384), so keep an eye on the pool. Collision linter: no holes; 12 T-junctions of at most 2 units; low spots only under ramps, arms and crater rims.

## What is left

1. The machines, enemies, meteors, six stars (`bhvCcStarMarker` for vanilla bosses), 100-coin star in every act, test per star and machine.
2. The lookout with its 1-up and the far world can't be reached before the mobile and the comet move.
3. Not tried by a human: difficulty and camera feel come from scripted walks and screenshots.
