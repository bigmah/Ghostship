# The Forgotten Wing: design

Behind a blank wall of Peach's castle lies a wing nobody has opened for years: a nursery, a conservatory, the royal kitchen,
an observatory under the roof and a cellar full of old fairground props. In each hangs a painting, and in each painting
Bowser's minions have hidden seven Power Stars. Five courses, 35 stars, 155 in total.

The bar: a player who knows Super Mario 64 by heart should believe these are lost levels. Same scale, same readable shapes, same small
painterly textures, same generosity with coins; and in every course at least three ideas that the original never had.

## Rules for every course

- 6 named stars + the 100-coin star. Exactly 8 red coins. At least 130 coins reachable in every act (yellow 1, red 2, blue 5).
- One big landmark visible from the start; the route to it is readable without a sign. A loop, not a corridor: falling costs time, rarely a life.
- A second area (interior, slide or boss room) reached by a door, pipe or hole, with its own look and camera.
- At least three custom moving things with their own model, collision, sound and behavior, that are fun to stand on or trigger.
- 12+ enemies of 4+ kinds that suit the theme, 3-6 signs with useful or funny text, 3+ 1-ups, one of them well hidden, one blue coin switch, one pair of
  fading warps, a cannon or another way to fly somewhere, a heart where fights are.
- Acts change something: a boss is gone after its act, a gate is open, a race appears.
- Edges end in something believable (walls, cliffs, water, void with a death plane 3000 below), never in a cut-off texture.
- Budget per area: up to about 9000 visible and 5000 collision triangles, 250 objects.
- Text in the voice of the original: short, warm, a little silly. Star names in capitals, at most 30 characters.

## Contracts

| Course | Folder, ids | Start | Star exit 0xF0 to | Death exit 0xF1 to | Dialogs |
|---|---|---|---|---|---|
| 16 Toybox Tumble | `tbt` | area 1, node 0x0A | LEVEL_CASTLE area 4 node 0x32 | area 4 node 0x64 | 180-191 |
| 17 Windmill Hollow | `wmh` | area 1, node 0x0A | LEVEL_CASTLE area 4 node 0x33 | area 4 node 0x65 | 192-203 |
| 18 Sweet, Sweet Summit | `sss` | area 1, node 0x0A | LEVEL_CASTLE area 4 node 0x34 | area 4 node 0x66 | 204-215 |
| 19 Midnight Carnival | `mnc` | area 1, node 0x0A | LEVEL_CASTLE area 6 node 0x32 | area 6 node 0x64 | 216-227 |
| 20 Starlight Orrery | `slo` | area 1, node 0x0A | LEVEL_CASTLE area 5 node 0x32 | area 5 node 0x64 | 228-239 |

Both exits have to exist in every area of a course. Models of a course use ids 0x03-0x16 and 0x35-0x53. Backgrounds `BACKGROUND_TBT` ... `BACKGROUND_SLO`,
music `SEQ_LEVEL_TBT` ... `SEQ_LEVEL_SLO` (second areas may use original tracks).

## The castle

New areas of LEVEL_CASTLE, entered through warp doors cut into blank walls (`castle_doorways`), with the castle music running on.

- **Area 4, the Forgotten Wing**, from the lobby wall left of the entrance (wall L1), open from the beginning. A long gallery (room 1) in the lobby's
  style gone to seed: faded carpet, tall moonlit windows, dust sheets over armour, empty picture frames. Three doors:
  - *Nursery* (room 2): pastel star wallpaper, blocks, a rocking horse, a toy chest, a cot. Painting of **Toybox Tumble**. Open.
  - *Conservatory* (room 3): glass roof and iron ribs with warm light falling in, palms, vines, a little fountain, orange leaves drifting in from the
    painting. **Windmill Hollow**. Door asks for 5 stars.
  - *Royal kitchen* (room 4): checkered tiles, a copper hood over a glowing stove, hanging pans, a table with an absurdly tall cake. **Sweet, Sweet
    Summit**. Door asks for 10 stars.
- **Area 5, the Observatory**, from the second-floor hall (wall U1): round room under a dome with a slit open to the stars, brass telescope with a
  platform to climb, a star map in the floor, bookshelves, a small turning model of the planets. **Starlight Orrery**. Door asks for 35 stars.
- **Area 6, the Old Cellar**, from the basement (wall B1): vaulted brick, barrels, a carousel horse under a cloth, a faded poster wall, a single
  swinging lamp, a ticket booth. **Midnight Carnival**. Door asks for 15 stars.
- Every room has a Toad or a sign that hints at the course, a small secret (hidden 1-up, coins behind something), and at least 1200 units of clear floor
  in front of the painting, because that's where the camera flies when Mario is thrown out.
- "Exit course" from a new course returns to the room with its painting.

## 16 Toybox Tumble (`tbt`)

Mario is as small as a tin soldier in a giant child's playroom at bedtime. *Look*: warm lamplight, wooden floorboards wide as streets, wallpaper with clouds and
stars as the horizon, a window with the real night sky, saturated painted-wood toys with soft bevels, letters and numbers on blocks. Room about 13000 x 13000, 6000 high.
*Landmarks*: the block castle (alphabet blocks, 2500 high) on a round green rug; the bed as a quilted mountain range with a tunnel below; the bookshelf as a
cliff with ledges; a toy train on a loop of track that runs through the bed tunnel and past the castle; a marble run from the top of the shelf; a chest of drawers with drawers as steps.
*Custom*: the **train** (engine and three wagons, rideable, whistles, keeps going round); **dominoes** that topple one after another when the first is
ground-pounded or kicked and become a staircase or bridge; the **jack-in-the-box** (pound the crank box, music, then it launches Mario very high); marbles rolling
down the run; a spinning top as a moving, tilting platform; piano keys that sink and sound.
*Area 2*: inside the doll's house: tiny furniture rooms at Mario size, slightly eerie, one hidden puzzle.
1. CLIMB THE BLOCK CASTLE  2. ALL ABOARD THE TOY TRAIN  3. TOPPLE THE DOMINOES  4. MARBLE RUN MADNESS  5. RED COINS ON THE BOOKSHELF  6. JACK'S BIG BOUNCE

## 17 Windmill Hollow (`wmh`)

A valley in October, ten minutes before sunset. *Look*: orange and crimson trees, long purple shadows, golden fog, a painted sunset sky, stone walls, wooden
fences, leaves drifting. *Landmarks*: the great windmill on the central hill, its sails turning; a river from a waterfall through a watermill, under a covered
bridge and into a pond; a red barn; a pumpkin field; a corn maze seen from above; a scarecrow.
*Custom*: **sails** (four arms turning slowly, wooden lattice platforms to ride and jump between, true collision); the **water wheel** (paddles as an endless lift);
a **hot-air balloon** that takes Mario from the barn roof across the valley and comes back; hay bales that roll when pushed or that bounce; wind gusts with visible leaves; a gate that opens with a purple switch.
*Area 2*: inside the windmill: a tall round shaft of turning gears, a grindstone, sacks on a hoist, wooden stairs that break off, the way out onto the balcony at the top.
1. TO THE TOP OF THE WINDMILL  2. LEAP FROM SAIL TO SAIL  3. LOST IN THE CORN MAZE  4. RED COINS OF MILL RIVER  5. TROUBLE IN THE PUMPKIN PATCH (Wiggler)  6. BALLOON OVER THE HOLLOW

## 18 Sweet, Sweet Summit (`sss`)

A mountain that is a cake. *Look*: pastel but not pale: strawberry, mint, vanilla, chocolate; sponge layers in the cliffs, icing dripping over edges, sugar-crystal
sparkle, a pink candy-floss sky. *Landmarks*: the four-tier cake (spiral path round it, candles on top); a river of hot fudge with cookie rafts; ice-cream cone peaks;
a forest of lollipops and candy canes (poles); a gingerbread house; a wafer bridge; a doughnut to jump through.
*Custom*: **jelly** that throws Mario up (with wobble); **cookie rafts** that drift on the fudge river, dip under Mario's weight and crumble if he waits; **peppermint discs** that turn; **candles** Mario
puts out by jumping onto them, all five before they relight; a giant rolling jawbreaker on the path.
*Area 2*: an icing slide inside the cake (long, with branches, gumdrop bumpers), or the gingerbread house's oven as the boss arena.
1. TO THE TOP OF THE CAKE  2. BLOW OUT THE CANDLES  3. HOT FUDGE RAPIDS  4. ICE CREAM PEAK RED COINS  5. THE BURNT BISCUIT BULLY (Big Bully)  6. SLIP DOWN THE ICING SLIDE

## 19 Midnight Carnival (`mnc`)

A travelling fair that closed a hundred years ago and still opens every midnight. *Look*: deep blue night with violet fog near the ground, strings of warm bulbs, red
and cream striped canvas, chipped paint, pools of lamplight on wet cobbles (baked lamps), a huge moon. Spooky, never gory. *Landmarks*: the giant wheel; the big top; the
carousel; the wooden coaster whose track loops over the whole park; the midway with stalls; the entrance arch with glowing letters.
*Custom*: the **giant wheel** (eight gondolas that stay level, rideable); the **carousel** (turning floor, horses that rise and fall as steps); the **high striker** (ground-pound the pad, the puck
climbs, rings the bell only from high enough); the **ghost coaster** cart to ride or outrun; balloons to pop; bulbs that blink in chase patterns.
*Area 2*: inside the big top: ring, trapeze platforms, spotlights, Big Boo and his troupe.
1. RIDE THE GIANT WHEEL  2. BIG BOO UNDER THE BIG TOP  3. RING THE HIGH STRIKER  4. RUNAWAY GHOST COASTER  5. RED COINS AFTER DARK  6. POP THE FIVE BALLOONS

## 20 Starlight Orrery (`slo`)

A brass model of the heavens as big as a mountain, floating in the night, still ticking. *Look*: polished brass, dark walnut and deep blue enamel against a star field with a painted nebula;
planets like toys, each with its own colours; everything lit by the glowing sun in the middle. Low gravity on the planets (about 60 %: higher, slower jumps; the sign explains it).
*Landmarks*: the brass sun; the great toothed ring around it; planets on long arms (a mossy green one, a red desert one, a blue ice one, a ringed one, a grey moon with craters); the
observatory balcony where Mario starts; a comet passing by.
*Custom*: **arms** that carry the planets round (slow, rideable, walkable spheres made of flat-topped caps so that floors stay floors); the **toothed ring** that turns in steps like a clock; the **comet** that
flies a loop with Mario on its back; **star switches** that draw a constellation line by line when stepped on in turn; meteors.
*Area 2*: the clockwork inside the sun: glowing gears, pendulum, pistons.
1. REACH THE BRASS SUN  2. HOP ACROSS THE MOON  3. RIDE THE COMET'S TAIL  4. RED COINS ROUND THE RINGS  5. DRAW THE CONSTELLATION  6. CLOCKWORK AT THE CORE

## Music

One original track per course, played with the game's own instruments (`expansion/music`), 60-120 s loops, each hummable:
a toy-soldier march for music box and toy drums (16); a warm folk waltz with flute, accordion and strings (17); a bouncing, slightly cheeky glockenspiel and pizzicato
tune (18); a crooked fairground waltz on organ and harpsichord, in a minor key (19); a slow, wide, glittering piece for celesta, choir and strings that never quite settles (20).
