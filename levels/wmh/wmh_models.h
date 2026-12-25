#pragma once
// Models of Windmill Hollow, loaded by script.c. The course may use 0x03-0x16 and 0x35-0x53.

#define MODEL_WMH_TREE_ORANGE  0x03
#define MODEL_WMH_TREE_CRIMSON 0x04
#define MODEL_WMH_TREE_GOLD    0x05
#define MODEL_WMH_POPLAR       0x06
#define MODEL_WMH_SAILS        0x07 // four arms, turns about z, hub at the origin
#define MODEL_WMH_SAIL_BOARD   0x08 // hangs from a pin at the origin
#define MODEL_WMH_WHEEL        0x09 // water wheel, turns about x
#define MODEL_WMH_BALLOON      0x0A // the floor of the basket is y = 0
#define MODEL_WMH_GEAR_MID     0x0B // gears lie flat, their top is y = 0
#define MODEL_WMH_GEAR_GREAT   0x0C
#define MODEL_WMH_GEAR_PINION  0x0D
#define MODEL_WMH_BRAKE_WHEEL  0x0E // stands upright, turns about z
#define MODEL_WMH_RUNNER_STONE 0x0F // upper millstone, its top is y = 0
#define MODEL_WMH_HOIST        0x10 // pallet, its top is y = 0; the rope reaches 1900 up
#define MODEL_WMH_MAZE_GATE    0x11 // along x, foot at y = 0
#define MODEL_WMH_HAY_BALE     0x12 // round bale, axis along x, centre at the origin, radius 190
#define MODEL_WMH_LEAF         0x13 // lies flat; for the wind
#define MODEL_WMH_LIFT         0x14 // the miller's lift, its top is y = 0
#define MODEL_WMH_BELL         0x15 // hangs from the origin
#define MODEL_WMH_WHEEL_BOARD  0x16 // hangs from the origin
#define MODEL_WMH_BALLOON_DOOR 0x35 // front wall of the basket
#define MODEL_WMH_PILOT        0x36 // an old hat
#define MODEL_WMH_BURNER_FLAME 0x37
#define MODEL_WMH_BIG_PUMPKIN  0x38 // foot at the origin
#define MODEL_WMH_SHELL        0x39 // the same, burst
#define MODEL_WMH_CHUNK        0x3A // piece of pumpkin
#define MODEL_WMH_CROW_UP      0x3B
#define MODEL_WMH_CROW_DOWN    0x3C
#define MODEL_WMH_STRAW        0x3D // a wisp of straw
#define MODEL_WMH_ROPE         0x3E // of the lift: 1000 long, stands on the origin
// the trees, half and mostly transparent, for lookout.c
#define MODEL_WMH_TREE_ORANGE_A  0x3F
#define MODEL_WMH_TREE_ORANGE_B  0x40
#define MODEL_WMH_TREE_CRIMSON_A 0x41
#define MODEL_WMH_TREE_CRIMSON_B 0x42
#define MODEL_WMH_TREE_GOLD_A    0x43
#define MODEL_WMH_TREE_GOLD_B    0x44
#define MODEL_WMH_POPLAR_A       0x45
#define MODEL_WMH_POPLAR_B       0x46
// garden.c
#define MODEL_WMH_GLOW         0x47 // light round a lamp
#define MODEL_WMH_PUFF         0x48 // smoke, spray
#define MODEL_WMH_PUFF_THIN    0x49
#define MODEL_WMH_FOAM_RING    0x4A // lies flat
#define MODEL_WMH_EYES         0x4B
#define MODEL_WMH_APPLE_TREE   0x4C
#define MODEL_WMH_APPLE        0x4D
#define MODEL_WMH_STAGE_GATE   0x4E // along x, foot at the origin
#define MODEL_WMH_APPLE_TREE_A 0x4F // half and mostly transparent, for lookout.c
#define MODEL_WMH_APPLE_TREE_B 0x50
