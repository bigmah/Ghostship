#define OBJECT_FIELDS_INDEX_DIRECTLY // has to come first: turns oFoo into a field index

#include "sm64.h"

#include "object_constants.h"
#include "game/object_list_processor.h"
#include "game/object_helpers.h"
#include "engine/surface_load.h"
#include "behavior_macros.h"
#include "levels/sss/objects.h"

const BehaviorScript bhvSssSolid[] = {
    BEGIN(OBJ_LIST_SURFACE),
    OR_INT(oFlags, (OBJ_FLAG_COMPUTE_DIST_TO_MARIO | OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE)),
    SET_FLOAT(oCollisionDistance, 1500),
    SET_FLOAT(oDrawingDistance, 16000),
    SET_HOME(),
    CALL_NATIVE(bhv_sss_solid_init),
    BEGIN_LOOP(),
        CALL_NATIVE(load_object_collision_model),
    END_LOOP(),
};

const BehaviorScript bhvSssFlame[] = {
    BEGIN(OBJ_LIST_DEFAULT),
    OR_INT(oFlags, OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE),
    SET_FLOAT(oDrawingDistance, 16000),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_sss_flame_loop),
    END_LOOP(),
};

const BehaviorScript bhvSssLakitu[] = {
    BEGIN(OBJ_LIST_DEFAULT),
    BEGIN_LOOP(),
        CALL_NATIVE(bhv_sss_lakitu_loop),
    END_LOOP(),
};
