#ifndef SLO_OBJECTS_H
#define SLO_OBJECTS_H

#include "types.h"

// Models of Starlight Orrery (ids 0x03-0x16 and 0x35-0x53 belong to the course that is loaded).
#define MODEL_SLO_GEAR_RING       0x03
#define MODEL_SLO_GEAR_STEPS      0x04
#define MODEL_SLO_MOBILE          0x05 // the three arms
#define MODEL_SLO_COMET           0x06
#define MODEL_SLO_STAR_SWITCH     0x07
#define MODEL_SLO_STAR_SWITCH_ON  0x08
#define MODEL_SLO_LIGHT_LINE      0x09
#define MODEL_SLO_METEOR          0x0A
#define MODEL_SLO_CORE_GEAR       0x0B
#define MODEL_SLO_CORE_PISTON     0x0C
#define MODEL_SLO_CORE_PENDULUM   0x0D
#define MODEL_SLO_CORE_WHEEL      0x0E
#define MODEL_SLO_WORLD_0         0x0F // the planets that hang from the mobile
#define MODEL_SLO_WORLD_1         0x10
#define MODEL_SLO_WORLD_2         0x11
#define MODEL_SLO_CLOCK_HAND      0x12
#define MODEL_SLO_CORE_COG        0x13
#define MODEL_SLO_MOONLET         0x14
#define MODEL_SLO_HELMET          0x15
#define MODEL_SLO_GLOW            0x16
#define MODEL_SLO_METEOR_MARK     0x35
#define MODEL_SLO_PENDULUM_ROD    0x36
#define MODEL_SLO_SPINDRIFT       0x37 // the vanilla ids of these two collide with the Pokey's
#define MODEL_SLO_BULLY           0x38
#define MODEL_SLO_CORE_COG_1      0x39
#define MODEL_SLO_SUN             0x3A // its head, looking friendly
#define MODEL_SLO_HELMET_SHARD    0x3B
#define MODEL_SLO_SUN_BLINK       0x3C
#define MODEL_SLO_SUN_LAUGH       0x3D
#define MODEL_SLO_SUN_GASP        0x3E
#define MODEL_SLO_HOOP_0          0x3F
#define MODEL_SLO_HOOP_1          0x40
#define MODEL_SLO_WALL_GEAR       0x41
#define MODEL_SLO_LAUNCH_STAR     0x42
#define MODEL_SLO_LAUNCH_TOP      0x43
#define MODEL_SLO_DROP            0x44
#define MODEL_SLO_HALO            0x45

// area 1
extern const BehaviorScript bhvSloGearRing[];
extern const BehaviorScript bhvSloGearSteps[];
extern const BehaviorScript bhvSloClockHand[];
extern const BehaviorScript bhvSloMobile[];
extern const BehaviorScript bhvSloMobileWorld[];
extern const BehaviorScript bhvSloMoonlet[];
extern const BehaviorScript bhvSloComet[];
extern const BehaviorScript bhvSloConstellation[];
extern const BehaviorScript bhvSloStarSwitch[];
extern const BehaviorScript bhvSloLightLine[];
extern const BehaviorScript bhvSloMeteorShower[];
extern const BehaviorScript bhvSloMeteor[];
extern const BehaviorScript bhvSloMeteorMark[];
extern const BehaviorScript bhvSloMoonGoomba[];
extern const BehaviorScript bhvSloEmber[];
extern const BehaviorScript bhvSloSun[];
extern const BehaviorScript bhvSloHalo[];
extern const BehaviorScript bhvSloTurner[]; // both areas
extern const BehaviorScript bhvSloLaunchStar[];
extern const BehaviorScript bhvSloLaunchTop[];
extern const BehaviorScript bhvSloWorld[];
extern const BehaviorScript bhvSloAir[]; // both areas
extern const BehaviorScript bhvSloPuff[];
// area 2
extern const BehaviorScript bhvSloCoreGear[];
extern const BehaviorScript bhvSloCorePiston[];
extern const BehaviorScript bhvSloCorePendulum[];
extern const BehaviorScript bhvSloPendulumRod[];
extern const BehaviorScript bhvSloCoreWheel[];
extern const BehaviorScript bhvSloCoreCog[];
extern const BehaviorScript bhvSloHeartGlow[];
extern const BehaviorScript bhvSloHeartDrop[];

extern void bhv_slo_gear_ring_loop(void);
extern void bhv_slo_gear_steps_loop(void);
extern void bhv_slo_clock_hand_loop(void);
extern void bhv_slo_mobile_loop(void);
extern void bhv_slo_mobile_world_init(void);
extern void bhv_slo_mobile_world_loop(void);
extern void bhv_slo_moonlet_loop(void);
extern void bhv_slo_comet_init(void);
extern void bhv_slo_comet_loop(void);
extern void bhv_slo_constellation_init(void);
extern void bhv_slo_constellation_loop(void);
extern void bhv_slo_star_switch_loop(void);
extern void bhv_slo_light_line_loop(void);
extern void bhv_slo_meteor_shower_loop(void);
extern void bhv_slo_meteor_loop(void);
extern void bhv_slo_meteor_mark_loop(void);
extern void bhv_slo_moon_goomba_loop(void);
extern void bhv_slo_ember_loop(void);
extern void bhv_slo_core_gear_loop(void);
extern void bhv_slo_core_piston_loop(void);
extern void bhv_slo_core_pendulum_init(void);
extern void bhv_slo_core_pendulum_loop(void);
extern void bhv_slo_core_wheel_loop(void);
extern void bhv_slo_core_cog_init(void);
extern void bhv_slo_core_cog_loop(void);
extern void bhv_slo_heart_glow_loop(void);
extern void bhv_slo_heart_drop_loop(void);
extern void bhv_slo_sun_loop(void);
extern void bhv_slo_turner_loop(void);
extern void bhv_slo_launch_star_init(void);
extern void bhv_slo_launch_star_loop(void);
extern void bhv_slo_world_loop(void);
extern void bhv_slo_air_loop(void);
extern void bhv_slo_puff_loop(void);

#endif
