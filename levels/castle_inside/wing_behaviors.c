#define OBJECT_FIELDS_INDEX_DIRECTLY // first of all: turns oFoo into a field index

#include "sm64.h"

#include "object_constants.h"
#include "game/behavior_actions.h"
#include "game/object_list_processor.h"
#include "game/object_helpers.h"
#include "engine/surface_load.h"
#include "behavior_macros.h"
#include "wing_objects.h"

// Behaviors of the things in the Forgotten Wing. What they do is in wing_objects.c.

const BehaviorScript bhvWingSpin[] = {
    BEGIN(OBJ_LIST_DEFAULT),
    OR_INT(oFlags, OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE),
    SET_FLOAT(oDrawingDistance, 8000),
    SET_HOME(),
    CALL_NATIVE(bhv_init_room),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_wing_spin_loop),
    END_LOOP(),
};

const BehaviorScript bhvWingTrain[] = {
    BEGIN(OBJ_LIST_SURFACE),
    OR_INT(oFlags, (OBJ_FLAG_COMPUTE_DIST_TO_MARIO | OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE)),
    LOAD_COLLISION_DATA(wing_train_engine_collision),
    SET_FLOAT(oCollisionDistance, 700),
    SET_FLOAT(oDrawingDistance, 8000),
    CALL_NATIVE(bhv_init_room),
    CALL_NATIVE(bhv_wing_train_init),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_wing_train_loop),
        CALL_NATIVE(load_object_collision_model),
    END_LOOP(),
};

const BehaviorScript bhvWingRockingHorse[] = {
    BEGIN(OBJ_LIST_SURFACE),
    OR_INT(oFlags, (OBJ_FLAG_COMPUTE_DIST_TO_MARIO | OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE)),
    LOAD_COLLISION_DATA(wing_rocking_horse_collision),
    SET_FLOAT(oCollisionDistance, 800),
    SET_FLOAT(oDrawingDistance, 8000),
    SET_HOME(),
    CALL_NATIVE(bhv_init_room),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_wing_rocking_horse_loop),
        CALL_NATIVE(load_object_collision_model),
    END_LOOP(),
};

const BehaviorScript bhvWingSheet[] = {
    BEGIN(OBJ_LIST_GENACTOR),
    OR_INT(oFlags, (OBJ_FLAG_COMPUTE_DIST_TO_MARIO | OBJ_FLAG_COMPUTE_ANGLE_TO_MARIO | OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE)),
    SET_FLOAT(oDrawingDistance, 8000),
    SET_HOME(),
    CALL_NATIVE(bhv_init_room),
    CALL_NATIVE(bhv_wing_sheet_init),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_wing_sheet_loop),
    END_LOOP(),
};

const BehaviorScript bhvWingLeaves[] = {
    BEGIN(OBJ_LIST_DEFAULT),
    CALL_NATIVE(bhv_init_room),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_wing_leaves_loop),
    END_LOOP(),
};

const BehaviorScript bhvWingLeaf[] = {
    BEGIN(OBJ_LIST_UNIMPORTANT),
    OR_INT(oFlags, OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE),
    CALL_NATIVE(bhv_wing_leaf_init),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_wing_leaf_loop),
    END_LOOP(),
};

const BehaviorScript bhvWingDangle[] = {
    BEGIN(OBJ_LIST_DEFAULT),
    OR_INT(oFlags, (OBJ_FLAG_COMPUTE_DIST_TO_MARIO | OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE)),
    SET_FLOAT(oDrawingDistance, 8000),
    SET_HOME(),
    CALL_NATIVE(bhv_init_room),
    CALL_NATIVE(bhv_wing_dangle_init),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_wing_dangle_loop),
    END_LOOP(),
};

const BehaviorScript bhvWingLampPool[] = {
    BEGIN(OBJ_LIST_DEFAULT),
    OR_INT(oFlags, OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE),
    SET_FLOAT(oDrawingDistance, 8000),
    BREAK(),
};

const BehaviorScript bhvWingFlicker[] = {
    BEGIN(OBJ_LIST_DEFAULT),
    OR_INT(oFlags, OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE),
    SET_FLOAT(oDrawingDistance, 8000),
    CALL_NATIVE(bhv_init_room),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_wing_flicker_loop),
    END_LOOP(),
};

const BehaviorScript bhvWingStove[] = {
    BEGIN(OBJ_LIST_DEFAULT),
    OR_INT(oFlags, (OBJ_FLAG_COMPUTE_DIST_TO_MARIO | OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE)),
    SET_FLOAT(oDrawingDistance, 8000),
    CALL_NATIVE(bhv_init_room),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_wing_stove_loop),
    END_LOOP(),
};

const BehaviorScript bhvWingSpark[] = {
    BEGIN(OBJ_LIST_UNIMPORTANT),
    OR_INT(oFlags, OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE),
    BILLBOARD(),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_wing_spark_loop),
    END_LOOP(),
};

const BehaviorScript bhvWingDoorLight[] = {
    BEGIN(OBJ_LIST_DEFAULT),
    OR_INT(oFlags, (OBJ_FLAG_COMPUTE_DIST_TO_MARIO | OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE)),
    SET_FLOAT(oDrawingDistance, 8000),
    CALL_NATIVE(bhv_init_room),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_wing_door_light_loop),
    END_LOOP(),
};

const BehaviorScript bhvWingFootsteps[] = {
    BEGIN(OBJ_LIST_UNIMPORTANT),
    OR_INT(oFlags, OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE),
    SET_HOME(),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_wing_footsteps_loop),
    END_LOOP(),
};

const BehaviorScript bhvWingTelescope[] = {
    BEGIN(OBJ_LIST_SURFACE),
    OR_INT(oFlags, (OBJ_FLAG_COMPUTE_DIST_TO_MARIO | OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE)),
    LOAD_COLLISION_DATA(wing_telescope_collision),
    SET_FLOAT(oCollisionDistance, 1600),
    SET_FLOAT(oDrawingDistance, 8000),
    CALL_NATIVE(bhv_init_room),
    CALL_NATIVE(bhv_wing_telescope_init),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_wing_telescope_loop),
        CALL_NATIVE(load_object_collision_model),
    END_LOOP(),
};

const BehaviorScript bhvWingScopeWheel[] = {
    BEGIN(OBJ_LIST_DEFAULT),
    OR_INT(oFlags, OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE),
    SET_FLOAT(oDrawingDistance, 8000),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_wing_scope_wheel_loop),
    END_LOOP(),
};

const BehaviorScript bhvWingHero[] = {
    BEGIN(OBJ_LIST_DEFAULT),
    OR_INT(oFlags, OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE),
    SET_FLOAT(oDrawingDistance, 8000),
    CALL_NATIVE(bhv_init_room),
    CALL_NATIVE(bhv_wing_hero_init),
    BREAK(),
};

const BehaviorScript bhvWingFountain[] = {
    BEGIN(OBJ_LIST_DEFAULT),
    OR_INT(oFlags, OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE),
    CALL_NATIVE(bhv_init_room),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_wing_fountain_loop),
    END_LOOP(),
};

const BehaviorScript bhvWingRing[] = {
    BEGIN(OBJ_LIST_UNIMPORTANT),
    OR_INT(oFlags, OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_wing_ring_loop),
    END_LOOP(),
};
