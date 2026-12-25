#ifndef MNC_OBJECTS_H
#define MNC_OBJECTS_H

#include "types.h"

// Midnight Carnival's own objects. Behavior scripts: behaviors.c. Logic: objects.c (scenery, confetti, helpers), rides.c (wheel,
// carousel, teacups, trapezes, spotlights), coaster.c (cart, spooks, the boom at the
// plunge), games.c (high striker, balloons, hoops, brass ring, big top show), guests.c (the public, ducks, camp fire, lights), halos.c.
// Parameters are in expansion/levels/mnc/NOTES.md.

// models: ids of the course, loaded in script.c
#define MODEL_MNC_WHEEL 0x03
#define MODEL_MNC_GONDOLA 0x04
#define MODEL_MNC_GONDOLA_BLUE 0x05
#define MODEL_MNC_CAROUSEL 0x06
#define MODEL_MNC_HORSE 0x07
#define MODEL_MNC_PUCK 0x08
#define MODEL_MNC_BELL 0x09
#define MODEL_MNC_PAD 0x0A
#define MODEL_MNC_CART 0x0B
#define MODEL_MNC_TRAPEZE 0x0D
#define MODEL_MNC_SPOTLIGHT 0x0E
#define MODEL_MNC_HORSE_DARK 0x0F
#define MODEL_MNC_BALLOON 0x35 // 35..39: red, blue, gold, green, purple
#define MODEL_MNC_CONFETTI 0x3A // 3A..3C: red, gold, blue
#define MODEL_MNC_SPOT_POOL 0x3D
#define MODEL_MNC_HOOP 0x3E
#define MODEL_MNC_TEACUPS 0x3F
#define MODEL_MNC_CUP 0x43 // 43..47: five patterns
#define MODEL_MNC_BRASS_RING 0x42

#define MODEL_MNC_GATE 0x0C
#define MODEL_MNC_GUEST 0x10 // 10..13: plain, top hat, straw hat, bow
#define MODEL_MNC_SEARCHLIGHT 0x14
#define MODEL_MNC_DUCK 0x15
#define MODEL_MNC_ALARM 0x16
#define MODEL_MNC_FLAMES 0x48 // 48 and 49 take turns
#define MODEL_MNC_GUEST_WORRIED 0x4A

// moods of the ghost guests, AA of bhvMncGuest
enum { MNC_QUEUE, MNC_KEEPER, MNC_CHEER, MNC_WORRY };

extern const BehaviorScript bhvMncScenery[];
extern const BehaviorScript bhvMncConfetti[];
extern const BehaviorScript bhvMncWheel[];
extern const BehaviorScript bhvMncGondola[];
extern const BehaviorScript bhvMncCarousel[];
extern const BehaviorScript bhvMncHorse[];
extern const BehaviorScript bhvMncTeacups[];
extern const BehaviorScript bhvMncCup[];
extern const BehaviorScript bhvMncTrapeze[];
extern const BehaviorScript bhvMncSpotlight[];
extern const BehaviorScript bhvMncSpotPool[];
extern const BehaviorScript bhvMncCart[];
extern const BehaviorScript bhvMncRider[];
extern const BehaviorScript bhvMncSpook[];
extern const BehaviorScript bhvMncStrikerPad[];
extern const BehaviorScript bhvMncPuck[];
extern const BehaviorScript bhvMncBell[];
extern const BehaviorScript bhvMncBalloon[];
extern const BehaviorScript bhvMncBalloonGoal[];
extern const BehaviorScript bhvMncHoop[];
extern const BehaviorScript bhvMncBrassRing[];
extern const BehaviorScript bhvMncRingmaster[];

extern const BehaviorScript bhvMncGate[];
extern const BehaviorScript bhvMncGuest[];
extern const BehaviorScript bhvMncDuck[];
extern const BehaviorScript bhvMncCampfire[];
extern const BehaviorScript bhvMncSearchlight[];
extern const BehaviorScript bhvMncAlarm[];
extern const BehaviorScript bhvMncOpening[];
extern const BehaviorScript bhvMncKeeper[];
extern const BehaviorScript bhvMncSlideView[];

extern void bhv_mnc_gate_loop(void);
extern void bhv_mnc_guest_init(void);
extern void bhv_mnc_guest_loop(void);
extern void bhv_mnc_duck_loop(void);
extern void bhv_mnc_campfire_loop(void);
extern void bhv_mnc_searchlight_loop(void);
extern void bhv_mnc_alarm_loop(void);
extern void bhv_mnc_opening_loop(void);
extern void bhv_mnc_keeper_loop(void);
extern void bhv_mnc_slide_view_loop(void);
extern void bhv_mnc_scenery_init(void);
extern void bhv_mnc_confetti_loop(void);
extern void bhv_mnc_wheel_init(void);
extern void bhv_mnc_wheel_loop(void);
extern void bhv_mnc_gondola_loop(void);
extern void bhv_mnc_carousel_init(void);
extern void bhv_mnc_carousel_loop(void);
extern void bhv_mnc_horse_loop(void);
extern void bhv_mnc_teacups_init(void);
extern void bhv_mnc_teacups_loop(void);
extern void bhv_mnc_cup_loop(void);
extern void bhv_mnc_trapeze_loop(void);
extern void bhv_mnc_spotlight_init(void);
extern void bhv_mnc_spotlight_loop(void);
extern void bhv_mnc_cart_init(void);
extern void bhv_mnc_cart_loop(void);
extern void bhv_mnc_rider_loop(void);
extern void bhv_mnc_spook_loop(void);
extern void bhv_mnc_striker_pad_init(void);
extern void bhv_mnc_striker_pad_loop(void);
extern void bhv_mnc_puck_loop(void);
extern void bhv_mnc_bell_loop(void);
extern void bhv_mnc_balloon_loop(void);
extern void bhv_mnc_balloon_goal_loop(void);
extern void bhv_mnc_hoop_loop(void);
extern void bhv_mnc_brass_ring_loop(void);
extern void bhv_mnc_ringmaster_loop(void);

// helpers in objects.c
void mnc_set_collision(s32 model);                                  // the collision that belongs to a model of the course
void mnc_move_to(f32 x, f32 y, f32 z);                              // moves o and publishes the change, so that Mario is carried
void mnc_draw_tilted(s16 pitch, s16 yaw, s16 roll);                 // after the collision was loaded: tilts what is seen only
void mnc_confetti(struct Object *at, f32 up, s32 count, f32 speed); // a burst of paper
struct Object *mnc_find(const BehaviorScript *behavior);            // the first object with this behavior, or NULL
void mnc_ride_camera(Vec3f eye, Vec3f focus, f32 speed);            // hold_camera until the player presses a C button
s32 mnc_mario_on(void);                                             // is Mario standing on o?
extern u32 gMncCheerUntil;                                          // gGlobalTimer until which the crowd round the high striker cheers
extern s32 gMncShowState;                                           // big top: 0 before the show, 1 announced, 2 fight, 3 over

// The coaster's track, generated by the level build: a closed loop of points about 100 apart, on top of the deck.
#define MNC_TRACK_COUNT 389
extern const Vec3s mnc_track[MNC_TRACK_COUNT];

// The shine round the lamps, one list per area, generated by the level build. A list ends with r = 0. Drawn by halos.c.
struct MncHalo {
    s16 x, y, z, r;
    u8 colour;
};
extern const struct MncHalo mnc_halos_1[];
extern const struct MncHalo mnc_halos_2[];
extern const u8 *const mnc_halo_texture;
extern Gfx *geo_mnc_halos(s32 callContext, struct GraphNode *node, Mat4 mtx);

#endif
