# The Forgotten Wing: how the added levels are made

Every added level is a Python script that builds a Blender scene and exports it to C, which is compiled into the game.

```sh
blender -b --python expansion/levels/<name>/build.py   # writes levels/<name>/<name>_assets.inc.c (+ _skybox.c) and a .blend
tools/harness/build.sh                                 # RECONFIGURE=1 when a .c file is new
tools/harness/run.py -c 'boot <name>; wait 60; shot a.png' --out <folder>
```

| Folder | What |
|---|---|
| `expansion/kit/` | `sm64kit.py` (scene description), `mesh.py` (shapes), `texgen.py` (textures), `exporter.py` (lighting, C output), `vanilla.py` |
| `expansion/levels/<name>/` | `build.py` and anything it needs. The `.blend` it writes isn't committed: it contains the game's own textures |
| `expansion/music/` | `m64lib.py` (composer), one script per track, output in `src/audio/custom/` |
| `levels/<name>/` | `script.c` (written by hand: warps, models, areas), `objects.c` + `objects.h` (its own behaviors), generated files |
| `src/port/text/<name>.inc.h` | course name, star names, dialogs |

**Never commit anything that contains the game's own art or sound.** Refer to its textures with `vanilla("archive/path")`; they're
read from the player's archive when the game runs.

## Units and axes

Everything is in game units: y up, Mario is 160 tall, yaw 0 faces +z and 90 faces +x. Faces are counter-clockwise from the front.
The world is x, z within ±8191, y within about -10900..20000.

## A level

```python
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "kit"))
from sm64kit import *          # Level, all of mesh.py, bpy helpers
import texgen as tg

L = Level("wmh")
L.sun((0.6, 0.7, 0.3), color=(0.75, 0.55, 0.38), ambient=(0.5, 0.45, 0.6), ground=(0.4, 0.3, 0.3))
L.fog((0.9, 0.6, 0.4), 985, 1000)
L.skybox("sky", tg.clouds(tg.sky_gradient("#28204a", "#b0506a", "#ffb060", "#ffd9a0")))

L.material("grass", tex=vanilla("textures/generic/bob_textures.05800"), tile=500, surface="SURFACE_NOISE_DEFAULT")
L.material("planks", tex=tg.planks(64, 64, "#8a5a33"), tile=300)
L.material("red", tint=(0.85, 0.2, 0.15))

a = L.area(1)
a.add("ground", terrain(-4000, -4000, 4000, 4000, 24, 24, lambda x, z: 0, "grass"))
a.add("barn", cbox(800, 0, 0, 900, 700, 1200, "planks") , room=0)
a.obj("MODEL_GOOMBA", "bhvGoomba", (500, 0, 300)).coin_ring((0, 100, 0))
a.collision("death", quad((-8191, -3000, 8191), (8191, -3000, 8191), (8191, -3000, -8191), (-8191, -3000, -8191)), "SURFACE_DEATH_PLANE")
a.camera("CAMERA_MODE_RADIAL", focus=(0, 0, 0)).sky("sky")

mill = L.model("sails", lit=True)      # -> wmh_sails_geo, wmh_sails_collision
mill.add("arms", box(-900, -40, -20, 900, 40, 20, "planks"))
L.export()
```

`levels/<name>/script.c` then uses `<name>_area_1_geo`, `<name>_area_1_collision`, `JUMP_LINK(<name>_area_1_objects)`, and
`<name>_area_1_rooms` when parts have a `room`. Look at an existing level for the includes.

### Level
- `material(name, tex, tile, surface, layer, tint, shade, alpha, fit, clamp, mirror, scroll, two_sided, collide, envmap, force, fog, rot, foliage)`
  - `tex`: a numpy image, `vanilla(path)`, a PNG path, a name from `texture()`, or None for plain colour. Up to 64x64 (or 128x32).
  - `tile`: units per repeat, or `(u, v)`. Characters read well at 200-600 units per 32-pixel repeat, like the original.
  - `layer`: `opaque`, `alpha` (cut-out), `transparent` (with `alpha=0.6`), `decal`, `transparent_decal` (coplanar details),
    `transparent_late` (drawn after those: a waterfall in front of shadows).
  - `surface`: any `SURFACE_*`; `force`: 4th value for wind, currents, moving sand. `collide=False`: look only.
  - `shade=False`: full bright, for lamps and signs. `foliage=True`: lit from above, for crossed planes. `envmap=True`: shiny.
  - `fit=True`: the face shows the whole image once (`picture()`, signs, windows). `scroll=(u, v)`: repeats per second; with
    `step=0.25` it jumps by quarter repeats, which turns a painted row of four bulbs into a running light.
- `sun(direction, color, ambient, ground, ao, ao_dist, shadow, max_edge)`: light baked into the vertices. Lower `max_edge` (default 700) gives
  finer shadows and more triangles; `area.add(..., max_edge=300)` does it for one part.
- The game takes the first floor in a list sorted by the height of each triangle's first corner, not the highest floor. A big sloping triangle that
  passes under another floor can hide it, and Mario sinks in. The exporter turns the corners so that this happens as little as possible, and says
  how many spots are left: split the lower floor there, so that a ring of it ends at the height of the upper one.
- `level.ceiling_inset = 4` lets the collision of all ceilings end 4 units before their outline. Without it a slab has spots beside its edge where
  rounding leaves the ceiling but not the floor, and Mario now and then bumps into thin air when he jumps off (default 0: off).
- `fog(color, start, end)`: 0..1000, very non-linear: 980 starts around 4300 units when far is 20000. `area.fog = False` switches it off.
- `skybox(name, image)`: use with `area.sky(name)` -> `BACKGROUND_<LEVEL>`. The horizon is at half height, it wraps around.
- `area(index)`, `model(name, shadow=, cull=, billboard=, scale=, lit=)`, `c(text)` for extra C.

### Area and Model
- `add(name, mesh, col=True, vis=True, room=0, max_edge=None, ao=True, surface=None)`; `collision(name, mesh, surface)` for invisible walls and
  death planes. Use simple invisible collision with `col=False` visuals for detailed things.
- `light(x, y, z, color, radius, intensity)`: a lamp baked into its surroundings, with shadows.
- Areas: `obj(model, behavior, pos, yaw, param, acts)`, `coins(points)`, `coin_line`, `coin_ring`, `water(x0, z0, x1, z1, y, mat)`,
  `camera(mode, focus=, far=, fov=)`, `sky(...)`, `envfx("ENVFX_SNOW_NORMAL")`, `node("GEO_...,")`, `room(i, sees=(...))`.
- Models: at most 1000 collision vertices, but it's reloaded every frame: keep it under 100 where you can. Baked models look best; `lit=True`
  for things that turn a lot. A model that's a different shape for its collision: `add(..., col=False)` plus `collision(...)`.

### Shapes (`mesh.py`; all return a Mesh; add them with `+`)
`quad box cbox bevel_box prism circle lathe cylinder cone disc ring sphere dome torus sweep tube road stairs ramp arch terrain fence cross_planes
picture spline helix`, methods `move scale rot_x rot_y rot_z flip two_sided paint remove warp bounds`. `mat` is a name, or a dict like
`{"top": "grass", "side": "dirt"}` for boxes and prisms.

### Blender itself (`sm64kit.py`)
- `modify(mesh, ("BEVEL", dict(width=0.2, segments=2)), ("DECIMATE", dict(ratio=0.5)), ...)`: any modifier. Modifier lengths: 1 = 100 units.
- `boolean(a, b, "DIFFERENCE")`, `text3d("CARNIVAL", size, depth, mat, side)`, `to_object(mesh)`, `from_object(ob)` for anything else bpy can do.

### Textures (`texgen.py`)
`grass planks bricks tiles cobble stripes checker dots shingles leaves water swirl bark metal glow speckle noise fbm ramp` and drawing helpers
(`draw`, `mask_circle`, `mask_rect`, `mask_poly`, `star_points`, `text`, `emboss`, `mix`, `paste`), skies (`sky_gradient`, `clouds`, `stars`),
`write_png(path, img, zoom)` and `sheet(path, [images])` to look at them.

## Shared game code

- `cc_objects.h`: `bhvCcMovingPlatform` (0xAABB00DD: speed, distance/50, 2 = vertical, 4 = waits for Mario), `bhvCcCollectItem` +
  `bhvCcCollectGoal` (star for collecting all N items), `bhvCcStarMarker` (where a vanilla boss drops its star),
  `bhvCcGravityZone` (0xAABB00DD: gravity in percent, radius/50, height/200 times 2: low gravity on planets).
  A machine that needs a wider view calls `camera_set_zone_view(extra distance, extra pitch)` in every frame of it.
- `geo_scroll_material`: used by `scroll`.
- Camera in the added courses follows the floor type: `SURFACE_CLOSE_CAMERA` and `SURFACE_NO_CAM_COL_SLIPPERY` close, `SURFACE_CAMERA_FREE_ROAM` free roam,
  `SURFACE_CAMERA_8_DIR` 8 directions, `SURFACE_BOSS_FIGHT_CAMERA` boss; any other floor returns to the area's own mode.
- `cc_camera_hold(x, y, z, focusX, focusY, focusZ, blend)`: an object holds the camera as long as it calls this every frame; it glides there and back in
  `blend` frames (0 cuts), and Mario's stick follows the new view. For rides and for showing what a switch did.
- Music: `SEQ_LEVEL_<NAME>`.
- A level's behaviors need two files: the scripts in one that starts with `#define OBJECT_FIELDS_INDEX_DIRECTLY`, the functions in another.
