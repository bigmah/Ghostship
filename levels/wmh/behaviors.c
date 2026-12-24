#define OBJECT_FIELDS_INDEX_DIRECTLY // has to come first: turns oFoo into a field index

#include "sm64.h"

#include "object_constants.h"
#include "game/object_list_processor.h"
#include "game/object_helpers.h"
#include "engine/surface_load.h"
#include "behavior_macros.h"
#include "wmh_objects.h"

// A machine that doesn't move yet: draws its model and is solid. Second parameter byte: index into sStillShapes (objects.c).
const BehaviorScript bhvWmhStill[] = {
    BEGIN(OBJ_LIST_SURFACE),
    OR_INT(oFlags, OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE),
    CALL_NATIVE(bhv_wmh_still_init),
    BEGIN_LOOP(),
        CALL_NATIVE(load_object_collision_model),
    END_LOOP(),
};
