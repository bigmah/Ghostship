#define OBJECT_FIELDS_INDEX_DIRECTLY // MUST be first: turns oFoo into a field index

#include "sm64.h"

#include "object_constants.h"
#include "game/object_list_processor.h"
#include "game/object_helpers.h"
#include "engine/surface_load.h"
#include "behavior_macros.h"
#include "levels/mnc/objects.h"

// clang-format off

#define START(list, reach) \
    BEGIN(list), \
    OR_INT(oFlags, (OBJ_FLAG_COMPUTE_DIST_TO_MARIO | OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE)), \
    SET_FLOAT(oCollisionDistance, reach), \
    SET_FLOAT(oDrawingDistance, 20000), \
    SET_HOME()

#define EVERY_FRAME(loop) \
    BEGIN_LOOP(), \
        CALL_NATIVE(loop), \
    END_LOOP()

// Solid machines are in the SURFACE list: their loops move them and then load the collision within `reach` of Mario.

const BehaviorScript bhvMncScenery[] = {
    START(OBJ_LIST_SURFACE, 1200),
    CALL_NATIVE(bhv_mnc_scenery_init),
    EVERY_FRAME(load_object_collision_model),
};

const BehaviorScript bhvMncConfetti[] = {
    BEGIN(OBJ_LIST_UNIMPORTANT),
    OR_INT(oFlags, OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE),
    EVERY_FRAME(bhv_mnc_confetti_loop),
};

// ---- rides.c ----
const BehaviorScript bhvMncWheel[] = {
    START(OBJ_LIST_SURFACE, 0),
    CALL_NATIVE(bhv_mnc_wheel_init),
    EVERY_FRAME(bhv_mnc_wheel_loop),
};

const BehaviorScript bhvMncGondola[] = {
    START(OBJ_LIST_SURFACE, 1100),
    EVERY_FRAME(bhv_mnc_gondola_loop),
};

const BehaviorScript bhvMncCarousel[] = {
    START(OBJ_LIST_SURFACE, 2200),
    CALL_NATIVE(bhv_mnc_carousel_init),
    EVERY_FRAME(bhv_mnc_carousel_loop),
};

const BehaviorScript bhvMncHorse[] = {
    START(OBJ_LIST_SURFACE, 700),
    EVERY_FRAME(bhv_mnc_horse_loop),
};

const BehaviorScript bhvMncTeacups[] = {
    START(OBJ_LIST_SURFACE, 1200),
    CALL_NATIVE(bhv_mnc_teacups_init),
    EVERY_FRAME(bhv_mnc_teacups_loop),
};

const BehaviorScript bhvMncCup[] = {
    START(OBJ_LIST_SURFACE, 800),
    EVERY_FRAME(bhv_mnc_cup_loop),
};

const BehaviorScript bhvMncTrapeze[] = {
    START(OBJ_LIST_SURFACE, 1000),
    EVERY_FRAME(bhv_mnc_trapeze_loop),
};

const BehaviorScript bhvMncSpotlight[] = {
    START(OBJ_LIST_DEFAULT, 0),
    CALL_NATIVE(bhv_mnc_spotlight_init),
    EVERY_FRAME(bhv_mnc_spotlight_loop),
};

const BehaviorScript bhvMncSpotPool[] = {
    START(OBJ_LIST_DEFAULT, 0),
    BREAK(),
};

// ---- coaster.c ----
const BehaviorScript bhvMncCart[] = {
    START(OBJ_LIST_SURFACE, 1200),
    CALL_NATIVE(bhv_mnc_cart_init),
    EVERY_FRAME(bhv_mnc_cart_loop),
};

const BehaviorScript bhvMncRider[] = { // DEFAULT: updated after Mario
    BEGIN(OBJ_LIST_DEFAULT),
    EVERY_FRAME(bhv_mnc_rider_loop),
};

const BehaviorScript bhvMncSpook[] = {
    START(OBJ_LIST_DEFAULT, 0),
    EVERY_FRAME(bhv_mnc_spook_loop),
};

const BehaviorScript bhvMncGate[] = {
    START(OBJ_LIST_SURFACE, 1500),
    EVERY_FRAME(bhv_mnc_gate_loop),
};

// ---- games.c ----
const BehaviorScript bhvMncStrikerPad[] = {
    START(OBJ_LIST_SURFACE, 1500),
    CALL_NATIVE(bhv_mnc_striker_pad_init),
    EVERY_FRAME(bhv_mnc_striker_pad_loop),
};

const BehaviorScript bhvMncPuck[] = {
    START(OBJ_LIST_DEFAULT, 0),
    EVERY_FRAME(bhv_mnc_puck_loop),
};

const BehaviorScript bhvMncBell[] = {
    START(OBJ_LIST_DEFAULT, 0),
    EVERY_FRAME(bhv_mnc_bell_loop),
};

const BehaviorScript bhvMncBalloon[] = {
    START(OBJ_LIST_LEVEL, 0),
    EVERY_FRAME(bhv_mnc_balloon_loop),
};

const BehaviorScript bhvMncBalloonGoal[] = {
    BEGIN(OBJ_LIST_LEVEL),
    OR_INT(oFlags, (OBJ_FLAG_PERSISTENT_RESPAWN | OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE)),
    EVERY_FRAME(bhv_mnc_balloon_goal_loop),
};

const BehaviorScript bhvMncHoop[] = {
    START(OBJ_LIST_DEFAULT, 0),
    EVERY_FRAME(bhv_mnc_hoop_loop),
};

const BehaviorScript bhvMncBrassRing[] = {
    START(OBJ_LIST_LEVEL, 0),
    EVERY_FRAME(bhv_mnc_brass_ring_loop),
};

const BehaviorScript bhvMncRingmaster[] = {
    START(OBJ_LIST_GENACTOR, 0),
    EVERY_FRAME(bhv_mnc_ringmaster_loop),
};

// ---- guests.c ----
const BehaviorScript bhvMncGuest[] = {
    START(OBJ_LIST_DEFAULT, 0),
    CALL_NATIVE(bhv_mnc_guest_init),
    EVERY_FRAME(bhv_mnc_guest_loop),
};

const BehaviorScript bhvMncDuck[] = {
    START(OBJ_LIST_LEVEL, 0),
    EVERY_FRAME(bhv_mnc_duck_loop),
};

const BehaviorScript bhvMncCampfire[] = {
    START(OBJ_LIST_DEFAULT, 0),
    EVERY_FRAME(bhv_mnc_campfire_loop),
};

const BehaviorScript bhvMncSearchlight[] = {
    START(OBJ_LIST_DEFAULT, 0),
    EVERY_FRAME(bhv_mnc_searchlight_loop),
};

const BehaviorScript bhvMncAlarm[] = {
    START(OBJ_LIST_DEFAULT, 0),
    EVERY_FRAME(bhv_mnc_alarm_loop),
};

const BehaviorScript bhvMncOpening[] = {
    START(OBJ_LIST_DEFAULT, 0),
    EVERY_FRAME(bhv_mnc_opening_loop),
};

const BehaviorScript bhvMncKeeper[] = { // DEFAULT: updated after Chuckya and his hand
    START(OBJ_LIST_DEFAULT, 0),
    EVERY_FRAME(bhv_mnc_keeper_loop),
};

const BehaviorScript bhvMncSlideView[] = {
    START(OBJ_LIST_DEFAULT, 0),
    EVERY_FRAME(bhv_mnc_slide_view_loop),
};
