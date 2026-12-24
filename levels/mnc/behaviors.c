#define OBJECT_FIELDS_INDEX_DIRECTLY // MUST be first: turns oFoo into a field index

#include "sm64.h"

#include "object_constants.h"
#include "game/object_list_processor.h"
#include "game/object_helpers.h"
#include "engine/surface_load.h"
#include "behavior_macros.h"
#include "levels/mnc/objects.h"

const BehaviorScript bhvMncScenery[] = {
    BEGIN(OBJ_LIST_SURFACE),
    OR_INT(oFlags, (OBJ_FLAG_COMPUTE_DIST_TO_MARIO | OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE)),
    SET_FLOAT(oCollisionDistance, 1200),
    SET_FLOAT(oDrawingDistance, 20000),
    CALL_NATIVE(bhv_mnc_scenery_init),
    BEGIN_LOOP(),
        CALL_NATIVE(load_object_collision_model),
    END_LOOP(),
};
