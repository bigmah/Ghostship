#define OBJECT_FIELDS_INDEX_DIRECTLY // MUST be first: turns oFoo into a field index

#include "sm64.h"

#include "object_constants.h"
#include "game/object_list_processor.h"
#include "game/object_helpers.h"
#include "engine/surface_load.h"
#include "behavior_macros.h"
#include "cc_objects.h"

const BehaviorScript bhvCcMovingPlatform[] = {
    BEGIN(OBJ_LIST_SURFACE),
    OR_INT(oFlags, (OBJ_FLAG_COMPUTE_DIST_TO_MARIO | OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE)),
    LOAD_COLLISION_DATA(cc_platform_collision),
    SET_FLOAT(oCollisionDistance, 1500),
    SET_FLOAT(oDrawingDistance, 12000),
    SET_HOME(),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_cc_moving_platform_loop),
        CALL_NATIVE(load_object_collision_model),
    END_LOOP(),
};

const BehaviorScript bhvCcCollectGoal[] = {
    BEGIN(OBJ_LIST_LEVEL),
    OR_INT(oFlags, (OBJ_FLAG_PERSISTENT_RESPAWN | OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE)),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_cc_collect_goal_loop),
    END_LOOP(),
};

const BehaviorScript bhvCcCollectItem[] = {
    BEGIN(OBJ_LIST_LEVEL),
    OR_INT(oFlags, OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE),
    BEGIN_LOOP(),
        SET_INT(oIntangibleTimer, 0),
        CALL_NATIVE(bhv_cc_collect_item_loop),
    END_LOOP(),
};

const BehaviorScript bhvCcStarMarker[] = {
    BEGIN(OBJ_LIST_DEFAULT),
    BREAK(),
};

const BehaviorScript bhvCcGravityZone[] = {
    BEGIN(OBJ_LIST_DEFAULT),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_cc_gravity_zone_loop),
    END_LOOP(),
};
