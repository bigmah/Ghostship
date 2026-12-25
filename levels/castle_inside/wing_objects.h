#ifndef CASTLE_INSIDE_WING_OBJECTS_H
#define CASTLE_INSIDE_WING_OBJECTS_H

#include "types.h"
#include "wing_assets.h"

// Model ids that nothing else uses in the castle (0x3A-0x63 without 0x44)
#define MODEL_WING_DOOR_5_STARS   0x3A
#define MODEL_WING_DOOR_10_STARS  0x3B
#define MODEL_WING_TRAIN_ENGINE   0x3C
#define MODEL_WING_TRAIN_WAGON    0x3D
#define MODEL_WING_ROCKING_HORSE  0x3E
#define MODEL_WING_MOBILE         0x3F
#define MODEL_WING_SHEET          0x40
#define MODEL_WING_DUST           0x41
#define MODEL_WING_LEAF           0x42
#define MODEL_WING_PAN            0x43
#define MODEL_WING_FLAME          0x45
#define MODEL_WING_LAMP           0x46
#define MODEL_WING_LAMP_POOL      0x47
#define MODEL_WING_ORRERY_SUN     0x48
#define MODEL_WING_ORRERY_1       0x49
#define MODEL_WING_ORRERY_2       0x4A
#define MODEL_WING_ORRERY_3       0x4B
#define MODEL_WING_ORRERY_4       0x4C
#define MODEL_WING_HEAVENS        0x4D
#define MODEL_WING_ARMILLARY      0x4E
#define MODEL_WING_BALLOON        0x4F
#define MODEL_WING_DOOR_15_STARS  0x50
#define MODEL_WING_DOOR_35_STARS  0x51
#define MODEL_WING_MOONLIGHT      0x52
#define MODEL_WING_STARLIGHT      0x53
#define MODEL_WING_EMBERLIGHT     0x54
#define MODEL_WING_FOOTSTEPS      0x55
#define MODEL_WING_TELESCOPE      0x56
#define MODEL_WING_SCOPE_WHEEL    0x57
#define MODEL_WING_HERO           0x58
#define MODEL_WING_STOVE_GLOW     0x59
#define MODEL_WING_SPARK          0x5A
#define MODEL_WING_WATER_RING     0x5B

// In the comments: AA = first, BB = second byte of the behavior parameter, 0xAABB0000

extern const BehaviorScript bhvWingSpin[];         // turns by BB * 4 (signed) per frame, bobs AA units up and down
extern const BehaviorScript bhvWingTrain[];        // toy train on its shelf in the nursery; BB: 0 engine, 1 and 2 wagons
extern const BehaviorScript bhvWingRockingHorse[]; // rocks harder under Mario; a 1-up for a good ride
extern const BehaviorScript bhvWingSheet[];        // the dust sheet that comes closer when nobody looks
extern const BehaviorScript bhvWingLeaves[];       // leaves blow out of a painting; the object faces like the painting
extern const BehaviorScript bhvWingLeaf[];
extern const BehaviorScript bhvWingDangle[];       // hangs and swings. AA: swing in units of 0x40; BB = 1: only when Mario hits it, 2: with a pool of light
extern const BehaviorScript bhvWingLampPool[];
extern const BehaviorScript bhvWingFlicker[];      // flames: AA: how much, in percent
extern const BehaviorScript bhvWingStove[];        // the same, and throws sparks
extern const BehaviorScript bhvWingSpark[];
extern const BehaviorScript bhvWingDoorLight[];    // light under a door in the original rooms; somebody walks past behind it
extern const BehaviorScript bhvWingFootsteps[];
extern const BehaviorScript bhvWingTelescope[];    // follows the sky tooth by tooth, a few degrees to and fro
extern const BehaviorScript bhvWingScopeWheel[];
extern const BehaviorScript bhvWingHero[];         // picture of Mario in the gallery, only there with all 35 stars of the wing
extern const BehaviorScript bhvWingFountain[];     // sound and rings
extern const BehaviorScript bhvWingRing[];

void bhv_wing_spin_loop(void);
void bhv_wing_train_init(void);
void bhv_wing_train_loop(void);
void bhv_wing_rocking_horse_loop(void);
void bhv_wing_sheet_init(void);
void bhv_wing_sheet_loop(void);
void bhv_wing_leaves_loop(void);
void bhv_wing_leaf_init(void);
void bhv_wing_leaf_loop(void);
void bhv_wing_dangle_init(void);
void bhv_wing_dangle_loop(void);
void bhv_wing_flicker_loop(void);
void bhv_wing_stove_loop(void);
void bhv_wing_spark_loop(void);
void bhv_wing_door_light_loop(void);
void bhv_wing_footsteps_loop(void);
void bhv_wing_telescope_init(void);
void bhv_wing_telescope_loop(void);
void bhv_wing_scope_wheel_loop(void);
void bhv_wing_hero_init(void);
void bhv_wing_fountain_loop(void);
void bhv_wing_ring_loop(void);

#endif // CASTLE_INSIDE_WING_OBJECTS_H
