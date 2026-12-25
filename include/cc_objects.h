#ifndef CC_OBJECTS_H
#define CC_OBJECTS_H

#include "types.h"

// custom behaviors
extern const BehaviorScript bhvCcMovingPlatform[];
extern const BehaviorScript bhvCcCollectGoal[];
extern const BehaviorScript bhvCcCollectItem[];
extern const BehaviorScript bhvCcStarMarker[];
extern const BehaviorScript bhvCcGravityZone[];

// native loop functions used by the behavior scripts
extern void bhv_cc_moving_platform_loop(void);
extern void bhv_cc_collect_item_loop(void);
extern void bhv_cc_collect_goal_loop(void);
extern void bhv_cc_gravity_zone_loop(void);
extern void cc_star_marker_override(f32 *x, f32 *y, f32 *z);

// Holds the camera: call it in every frame of the shot. The camera glides there and back in `blend` frames (0 cuts) and Mario's
// stick follows the new view. Cutscenes, first person view and cannons go first. In src/game/camera.c.
extern void cc_camera_hold(f32 x, f32 y, f32 z, f32 focusX, f32 focusY, f32 focusZ, s16 blend);
// A camera shot directed by an object: call it every frame for as long as the shot lasts, then the camera returns to Mario.
// glide: fly there and back; otherwise cut. Returns TRUE while the shot is on (another cutscene may be in the way).
extern s32 cc_watch(f32 x, f32 y, f32 z, f32 focusX, f32 focusY, f32 focusZ, s32 glide);

// The camera follows Mario under water from this depth on (and comes up again at half of it), for small tanks: the game waits for 800.
// Call it every frame.
extern void cc_dive_camera(f32 depth);
extern f32 cc_dive_depth(void);

// Plays a short sequence on the jingle player, transposed by semitones: notes of a toy piano, whistles, music boxes.
// The music plays on. Gives way to jingles (star, puzzle). seqId may have SEQ_VARIATION set.
extern void cc_play_note(u8 seqId, s32 semitones);

// custom models (GeoLayout) + collision, normally emitted by the exporter
extern const GeoLayout cc_platform_geo[];
extern const Collision cc_platform_collision[];

#endif
