#pragma once
// Behaviors of Windmill Hollow. Scripts: behaviors.c. Code: objects.c (machines), critters.c (animals, wind, hay, the patch).
#include "types.h"

// second parameter byte in brackets; everything else about the machines (places, sizes, speeds) stands at the top of the .c files
extern const BehaviorScript bhvWmhSails[];        // hub of the sails; also holds the camera of the ride
extern const BehaviorScript bhvWmhSailBoard[];    // [arm 0-3] one of the four boards
extern const BehaviorScript bhvWmhBell[];         // spawned by a board
extern const BehaviorScript bhvWmhBellStar[];     // star index in the first byte: appears here when all four bells have rung
extern const BehaviorScript bhvWmhWheel[];        // water wheel
extern const BehaviorScript bhvWmhWheelBoard[];   // [0-7]
extern const BehaviorScript bhvWmhBalloon[];
extern const BehaviorScript bhvWmhPart[];         // spawned: [0] door, [1] pilot, [2] flame of the balloon, [3] rope of the lift
extern const BehaviorScript bhvWmhMazeGate[];     // opened by the nearest bhvFloorSwitchHiddenObjects
extern const BehaviorScript bhvWmhGear[];         // [index into sGears]
extern const BehaviorScript bhvWmhHoist[];        // [0-1]
extern const BehaviorScript bhvWmhLift[];         // the miller's lift, takes Mario up

extern const BehaviorScript bhvWmhPumpkin[];      // star index in the first byte; [0] uneasy, [1] with the Wiggler, [2] burst
extern const BehaviorScript bhvWmhDebris[];       // spawned: pieces that fly and fall
extern const BehaviorScript bhvWmhHayBale[];      // Mario can push it and run on it
extern const BehaviorScript bhvWmhBaleCart[];     // sends bales down the road
extern const BehaviorScript bhvWmhRollingBale[];  // spawned by the cart
extern const BehaviorScript bhvWmhWind[];         // [radius / 50] gusts along its yaw
extern const BehaviorScript bhvWmhLeafFall[];     // leaves in the air round Mario, one per area
extern const BehaviorScript bhvWmhLeaf[];         // spawned
extern const BehaviorScript bhvWmhCrow[];         // [coins it drops the first time]

extern const BehaviorScript bhvWmhSmoke[];        // [0] a chimney, [1] spray of the waterfall (garden.c)
extern const BehaviorScript bhvWmhPuff[];         // spawned
extern const BehaviorScript bhvWmhFoam[];         // [0-2] rings of foam in the pool
extern const BehaviorScript bhvWmhGlow[];         // light round a lamp
extern const BehaviorScript bhvWmhEyes[];         // in the door of the pumpkin
extern const BehaviorScript bhvWmhAppleTree[];    // [1-3] coins or [4] a goomba, the first time it is shaken
extern const BehaviorScript bhvWmhApple[];        // spawned
extern const BehaviorScript bhvWmhStageGate[];    // bar of the landing stage, down only while the balloon is there

extern const BehaviorScript bhvWmhLookout[];      // the camera's helper in area 1: see-through trees, shots, the first picture (lookout.c)

void bhv_wmh_lookout_loop(void);
void bhv_wmh_smoke_loop(void);
void bhv_wmh_puff_loop(void);
void bhv_wmh_foam_loop(void);
void bhv_wmh_glow_loop(void);
void bhv_wmh_eyes_loop(void);
void bhv_wmh_apple_tree_loop(void);
void bhv_wmh_apple_loop(void);
void bhv_wmh_stage_gate_loop(void);
void bhv_wmh_sails_loop(void);
void bhv_wmh_sail_board_loop(void);
void bhv_wmh_bell_loop(void);
void bhv_wmh_bell_star_loop(void);
void bhv_wmh_wheel_loop(void);
void bhv_wmh_wheel_board_loop(void);
void bhv_wmh_balloon_loop(void);
void bhv_wmh_part_loop(void);
void bhv_wmh_maze_gate_loop(void);
void bhv_wmh_gear_loop(void);
void bhv_wmh_hoist_loop(void);
void bhv_wmh_lift_loop(void);
void bhv_wmh_pumpkin_loop(void);
void bhv_wmh_debris_loop(void);
void bhv_wmh_hay_bale_loop(void);
void bhv_wmh_bale_cart_loop(void);
void bhv_wmh_rolling_bale_loop(void);
void bhv_wmh_wind_loop(void);
void bhv_wmh_leaf_fall_loop(void);
void bhv_wmh_leaf_loop(void);
void bhv_wmh_crow_loop(void);

// for both .c files
void wmh_place(f32 x, f32 y, f32 z);
struct Object *wmh_throw(s32 model, f32 x, f32 y, f32 z, f32 forwardVel, f32 velY, f32 scale);
void wmh_leaf_at(f32 x, f32 y, f32 z, s16 yaw, f32 speed, s32 life);

#ifndef CLAMP
#define CLAMP(x, low, high) ((x) < (low) ? (low) : (x) > (high) ? (high) : (x))
#endif
