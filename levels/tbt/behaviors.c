#define OBJECT_FIELDS_INDEX_DIRECTLY // must come first: turns oFoo into a field index

#include "sm64.h"

#include "object_constants.h"
#include "game/object_list_processor.h"
#include "game/object_helpers.h"
#include "engine/surface_load.h"
#include "behavior_macros.h"
#include "objects.h"

#define SOLID(name, model, distance)                                                                     \
    const BehaviorScript name[] = {                                                                       \
        BEGIN(OBJ_LIST_SURFACE),                                                                          \
        OR_INT(oFlags, (OBJ_FLAG_COMPUTE_DIST_TO_MARIO | OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE)),             \
        LOAD_COLLISION_DATA(model##_collision),                                                           \
        SET_FLOAT(oCollisionDistance, distance),                                                          \
        SET_FLOAT(oDrawingDistance, 20000),                                                               \
        SET_HOME(),                                                                                       \
        BEGIN_LOOP(),                                                                                     \
            CALL_NATIVE(load_object_collision_model),                                                     \
        END_LOOP(),                                                                                       \
    }

#define LOOSE(name)                                                                                       \
    const BehaviorScript name[] = {                                                                       \
        BEGIN(OBJ_LIST_DEFAULT),                                                                          \
        OR_INT(oFlags, (OBJ_FLAG_COMPUTE_DIST_TO_MARIO | OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE)),             \
        SET_FLOAT(oDrawingDistance, 20000),                                                               \
        SET_HOME(),                                                                                       \
        BEGIN_LOOP(),                                                                                     \
        END_LOOP(),                                                                                       \
    }

SOLID(bhvTbtJackBox, tbt_jack_box, 1500);
SOLID(bhvTbtJackLid, tbt_jack_lid, 1500);
SOLID(bhvTbtTop, tbt_top, 1500);
SOLID(bhvTbtChestLid, tbt_chest_lid, 4000);
SOLID(bhvTbtMobile, tbt_mobile, 2500);
SOLID(bhvTbtDoll, tbt_doll_a, 800);
SOLID(bhvTbtFirePanel, tbt_fire_panel, 1500);
LOOSE(bhvTbtJackCrank);
LOOSE(bhvTbtMarble);
LOOSE(bhvTbtDollHead);

const BehaviorScript bhvTbtTrain[] = {
    BEGIN(OBJ_LIST_SURFACE),
    OR_INT(oFlags, (OBJ_FLAG_COMPUTE_DIST_TO_MARIO | OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE)),
    SET_FLOAT(oCollisionDistance, 1500),
    SET_FLOAT(oDrawingDistance, 20000),
    SET_HOME(),
    CALL_NATIVE(bhv_tbt_train_init),
    BEGIN_LOOP(),
        CALL_NATIVE(load_object_collision_model),
    END_LOOP(),
};

const BehaviorScript bhvTbtDomino[] = {
    BEGIN(OBJ_LIST_SURFACE),
    OR_INT(oFlags, (OBJ_FLAG_COMPUTE_DIST_TO_MARIO | OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE)),
    SET_FLOAT(oCollisionDistance, 2500),
    SET_FLOAT(oDrawingDistance, 20000),
    SET_HOME(),
    CALL_NATIVE(bhv_tbt_domino_init),
    BEGIN_LOOP(),
        CALL_NATIVE(load_object_collision_model),
    END_LOOP(),
};

const BehaviorScript bhvTbtPianoKey[] = {
    BEGIN(OBJ_LIST_SURFACE),
    OR_INT(oFlags, (OBJ_FLAG_COMPUTE_DIST_TO_MARIO | OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE)),
    SET_FLOAT(oCollisionDistance, 1200),
    SET_FLOAT(oDrawingDistance, 20000),
    SET_HOME(),
    CALL_NATIVE(bhv_tbt_piano_key_init),
    BEGIN_LOOP(),
        CALL_NATIVE(load_object_collision_model),
    END_LOOP(),
};
