#ifndef SSS_OBJECTS_H
#define SSS_OBJECTS_H

#include "types.h"

// Models of Sweet, Sweet Summit
#define MODEL_SSS_RAFT         0x35
#define MODEL_SSS_MINT         0x36
#define MODEL_SSS_CANDLE       0x37
#define MODEL_SSS_FLAME        0x38
#define MODEL_SSS_JELLY        0x39
#define MODEL_SSS_JAWBREAKER   0x3A
#define MODEL_SSS_BUMPER       0x3B
#define MODEL_SSS_RAFT_CRACKED 0x3C
#define MODEL_SSS_RAFT_BIT     0x3D
#define MODEL_SSS_SHARD        0x3E
#define MODEL_SSS_BUBBLE       0x3F
#define MODEL_SSS_BELL         0x40
#define MODEL_SSS_BELL_GOLD    0x41
#define MODEL_SSS_DOME         0x42

// The burnt bully takes the places of models that no object of this level uses (they are loaded with the bullies and the piranha plants)
#define MODEL_SSS_BOSS0        MODEL_BULLY_BOSS    // fresh from the oven
#define MODEL_SSS_BOSS1        MODEL_METALLIC_BALL // after one bath
#define MODEL_SSS_BOSS2        MODEL_CHAIN_CHOMP   // after two
#define MODEL_SSS_BOSS_FOOT    MODEL_KOOPA_FLAG

// Tables made by expansion/levels/sss/paths.py
extern const Vec3f sss_raft_path[]; // one point every 8 frames
extern const s32 sss_raft_path_count;
extern const s32 sss_raft_loop; // frames until a raft starts again
extern const Vec3f sss_jaw_path[]; // one point every 120 units
extern const s32 sss_jaw_path_count;

// Placed in the level. BB is the 2nd byte of the parameter, AA the first (index of a star).
extern const BehaviorScript bhvSssRaft[];       // BB: which one, they leave 64 frames apart
extern const BehaviorScript bhvSssMint[];       // turns; BB 1: the other way round
extern const BehaviorScript bhvSssCandle[];     // AA: star for having all of them dark
extern const BehaviorScript bhvSssJelly[];
extern const BehaviorScript bhvSssBell[];       // over the river; BB: which one
extern const BehaviorScript bhvSssDome[];       // AA: the star below it, which is free when all bells have rung
extern const BehaviorScript bhvSssJawMaker[];   // hole in the cake; BB: seconds between two jawbreakers
extern const BehaviorScript bhvSssBumper[];
extern const BehaviorScript bhvSssDoughnut[];   // in its hole: rewards the first jump through
extern const BehaviorScript bhvSssBully[];      // AA: his star
extern const BehaviorScript bhvSssFudge[];      // one per area 1: bubbles and sound of the river
extern const BehaviorScript bhvSssLakitu[];     // one per area 1: looks after the camera

// Made by the ones above
extern const BehaviorScript bhvSssFlame[];
extern const BehaviorScript bhvSssBossFoot[];   // two of them
extern const BehaviorScript bhvSssJawbreaker[];
extern const BehaviorScript bhvSssBubble[];
extern const BehaviorScript bhvSssDebris[];

extern void bhv_sss_raft_init(void);
extern void bhv_sss_raft_loop(void);
extern void bhv_sss_mint_loop(void);
extern void bhv_sss_candle_init(void);
extern void bhv_sss_candle_loop(void);
extern void bhv_sss_flame_loop(void);
extern void bhv_sss_jelly_init(void);
extern void bhv_sss_jelly_loop(void);
extern void bhv_sss_bell_init(void);
extern void bhv_sss_bell_loop(void);
extern void bhv_sss_dome_loop(void);
extern void bhv_sss_jaw_maker_loop(void);
extern void bhv_sss_jawbreaker_loop(void);
extern void bhv_sss_bumper_loop(void);
extern void bhv_sss_doughnut_loop(void);
extern void bhv_sss_bully_init(void);
extern void bhv_sss_bully_loop(void);
extern void bhv_sss_boss_foot_loop(void);
extern void bhv_sss_fudge_loop(void);
extern void bhv_sss_bubble_loop(void);
extern void bhv_sss_debris_loop(void);
extern void bhv_sss_lakitu_loop(void);

#endif
