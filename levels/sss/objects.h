#ifndef SSS_OBJECTS_H
#define SSS_OBJECTS_H

#include "types.h"

// Models of Sweet, Sweet Summit
#define MODEL_SSS_RAFT       0x35
#define MODEL_SSS_MINT       0x36
#define MODEL_SSS_CANDLE     0x37
#define MODEL_SSS_FLAME      0x38
#define MODEL_SSS_JELLY      0x39
#define MODEL_SSS_JAWBREAKER 0x3A
#define MODEL_SSS_BUMPER     0x3B

// 2nd parameter byte of bhvSssSolid: which collision it has
enum SssSolid { SSS_SOLID_RAFT, SSS_SOLID_MINT, SSS_SOLID_CANDLE, SSS_SOLID_JELLY, SSS_SOLID_BUMPER };

extern const BehaviorScript bhvSssSolid[]; // stands still, can be walked on
extern const BehaviorScript bhvSssFlame[]; // flame of a candle, only for show
extern const BehaviorScript bhvSssLakitu[]; // one per area 1: looks after the camera

extern void bhv_sss_solid_init(void);
extern void bhv_sss_flame_loop(void);
extern void bhv_sss_lakitu_loop(void);

#endif
