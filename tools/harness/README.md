# Test harness

Boots the real game into any level, drives Mario from a script, places the camera, takes screenshots and
dumps state. No window appears and no sound plays, and several runs can go at once.

```sh
tools/harness/build.sh                       # build, print errors only (RECONFIGURE=1 after adding files)
tools/harness/run.py -c 'boot LEVEL_BOB 1; wait 60; state; shot a.png' --out /tmp/shots
tools/harness/run.py script.txt --out /tmp/shots
```

The exit code is 0 when every `expect`/`goto`/`until` passed, 3 when one failed, 124 on a timeout.
One command per line (or `;` with `-c`), `#` starts a comment. The game runs at 30 frames per second.
Yaw is in degrees: 0 faces +z, 90 faces +x, 180 faces -z.

| Command | Effect |
|---|---|
| `boot <level> [act]` | Level to start in: `LEVEL_BOB`, its folder name `bob`, or a number. Without it the game starts at the title screen: `press START`, pick a file, and commands about Mario wait until the game runs |
| `warp <level> <area> <node> [act]` | Go to a warp node; waits until Mario can move. Nodes for star or death exits need a star collected first |
| `wait <frames>` | |
| `tp <x> <y> <z> [yaw]` | Teleport Mario |
| `tpobj <behavior> [index] [dx dy dz]` | Teleport to an object, e.g. `tpobj bhvStar 0` |
| `objaction <behavior> <index> <action>` | Set an object's `oAction`, e.g. to see the end of a boss without the fight |
| `hp <0-8>` | Wedges of health; with 0 Mario dies as soon as he stands |
| `goto <x> <z> [radius] [timeout] [mag]` | Run to a point, fails on timeout |
| `swim <x> <z> [y] [radius] [timeout]` | The same in water, with strokes, at the surface or at a depth. `goto` and `aim` steer relative to the camera, which swimming doesn't |
| `aim <x> <z> [mag]` / `aimobj <behavior> [index] [mag]` / `dir <yaw> [mag]` / `stick <x> <y>` | Keep running towards a point or an object, in a direction, or with a raw stick; doesn't block |
| `landon <behavior> [index]` | Steer towards an object and brake in time to come down on it, e.g. a moving platform; doesn't block |
| `press <button> [frames]` | A B Z START L R CU CD CL CR DU DD DL DR; doesn't block |
| `hold <button>` / `release <button>` / `stop` | `stop` lets go of everything |
| `until <value> <op> <n> [timeout]` | Wait until true. Values: x y z vy fvel yaw (degrees, -180..180) floory ceil hp coins stars lives level area act room grounded action redcoins coursestars star0 ... star6 (1 = collected, star6 is for 100 coins) camx camy camz cammode (the game's camera), and music (id of the level's music) loops dropped, see `music` |
| `until near <x> <y> <z> <radius> [timeout]` | |
| `until <behavior>:<index>:<x\|y\|z\|dist\|action\|timer> <op> <n>`, `<behavior>:count` | The same for an object, counted as in `tpobj`: `until WmhLift:0:y > 900`, `expect bhvGoomba:count == 3` |
| `until obj <behavior> <index> near <x> <y> <z> <radius> [timeout]`, `... yaw <degrees> <tolerance> [timeout]` | Wait for a moving object; `... exists [timeout]` and `... gone [timeout]` wait until there is (no) such object. Works with `expect` too. `any` as the index looks at all of them |
| `expect ...` | Like `until`, checked right now; prints PASS or FAIL |
| `cam <ex ey ez> <fx fy fz>` / `cam off` | Place the camera |
| `shot <name.png>` | Screenshot |
| `hud off\|on`, `god on`, `fast on\|off` | Hide the HUD, infinite health, run without drawing as fast as possible |
| `cap wing\|metal\|vanish [frames]`, `coins <n>`, `stars <n>`, `star <i>`, `flags <hex>` | Change state. `stars` fills the save from course 1 |
| `vel <forward> [y]`, `face <yaw>`, `action <hex> [arg]` | Mario's state |
| `state`, `trace <every n frames>`, `objects [filter]`, `floor <x y z>`, `surfaces` | Print |
| `music` | Print the music's id and tempo, the voices sounding now, and since the last `music`: the most voices at once (the engine has 16), how long notes were missing a voice (`dropped`, in audio buffers of 1/60 s) and how often the music looped |
| `record <name.wav>` / `record off` | Write what the game sounds like, music and effects, before the master volume (which is 0 in the harness) |
| `actselect on` | Show the star select screen on the next warp. `warp` then returns while it is open: `press A`, then `wait 90` |
| `cvar <name> <int>`, `echo <text>`, `exit` | |

Lines the game prints itself show up when they start with `DBG`: `printf("DBG timer %d\n", o->oTimer); fflush(stdout);`

## Working in parallel

`tools/harness/clone.sh <new folder> [branch]` makes an independent copy with its own build (about 2 minutes). Commit there,
then merge with `git fetch <folder> <branch> && git merge FETCH_HEAD`.
