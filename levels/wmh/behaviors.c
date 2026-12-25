#define OBJECT_FIELDS_INDEX_DIRECTLY // has to come first: turns oFoo into a field index

#include "sm64.h"

#include "object_constants.h"
#include "game/object_list_processor.h"
#include "game/object_helpers.h"
#include "engine/surface_load.h"
#include "behavior_macros.h"
#include "wmh_assets.h"
#include "wmh_objects.h"

#define FLAGS (OBJ_FLAG_COMPUTE_DIST_TO_MARIO | OBJ_FLAG_COMPUTE_ANGLE_TO_MARIO | OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE)

// name, collision, distance from which it is solid, distance from which it is seen, function
#define PLATFORM(name, shape, reach, seen, loop) \
const BehaviorScript name[] = { \
    BEGIN(OBJ_LIST_SURFACE), \
    OR_INT(oFlags, FLAGS), \
    LOAD_COLLISION_DATA(shape), \
    SET_FLOAT(oCollisionDistance, reach), \
    SET_FLOAT(oDrawingDistance, seen), \
    SET_HOME(), \
    BEGIN_LOOP(), \
        CALL_NATIVE(loop), \
        CALL_NATIVE(load_object_collision_model), \
    END_LOOP(), \
}

// the same without the collision: either none at all, or the function loads it
#define THING(name, list, seen, loop) \
const BehaviorScript name[] = { \
    BEGIN(list), \
    OR_INT(oFlags, FLAGS), \
    SET_FLOAT(oDrawingDistance, seen), \
    SET_HOME(), \
    BEGIN_LOOP(), \
        CALL_NATIVE(loop), \
    END_LOOP(), \
}

THING(bhvWmhSmoke, OBJ_LIST_DEFAULT, 100, bhv_wmh_smoke_loop);
THING(bhvWmhFoam, OBJ_LIST_DEFAULT, 12000, bhv_wmh_foam_loop);
THING(bhvWmhEyes, OBJ_LIST_DEFAULT, 5000, bhv_wmh_eyes_loop);
THING(bhvWmhApple, OBJ_LIST_UNIMPORTANT, 5000, bhv_wmh_apple_loop);
THING(bhvWmhPuff, OBJ_LIST_UNIMPORTANT, 9000, bhv_wmh_puff_loop);
THING(bhvWmhGlow, OBJ_LIST_DEFAULT, 7000, bhv_wmh_glow_loop);
THING(bhvWmhAppleTree, OBJ_LIST_DEFAULT, 14000, bhv_wmh_apple_tree_loop);
PLATFORM(bhvWmhStageGate, wmh_stage_gate_collision, 900, 7000, bhv_wmh_stage_gate_loop);
THING(bhvWmhLookout, OBJ_LIST_SPAWNER, 100, bhv_wmh_lookout_loop); // before the machines: their shots win
THING(bhvWmhSails, OBJ_LIST_SURFACE, 25000, bhv_wmh_sails_loop);
PLATFORM(bhvWmhSailBoard, wmh_sail_board_collision, 1500, 20000, bhv_wmh_sail_board_loop);
THING(bhvWmhBell, OBJ_LIST_LEVEL, 9000, bhv_wmh_bell_loop);
THING(bhvWmhBellStar, OBJ_LIST_LEVEL, 100, bhv_wmh_bell_star_loop);
THING(bhvWmhWheel, OBJ_LIST_SURFACE, 20000, bhv_wmh_wheel_loop);
PLATFORM(bhvWmhWheelBoard, wmh_wheel_board_collision, 1200, 14000, bhv_wmh_wheel_board_loop);
THING(bhvWmhBalloon, OBJ_LIST_SURFACE, 25000, bhv_wmh_balloon_loop);
THING(bhvWmhPart, OBJ_LIST_DEFAULT, 9000, bhv_wmh_part_loop);
PLATFORM(bhvWmhMazeGate, wmh_maze_gate_collision, 1500, 9000, bhv_wmh_maze_gate_loop);
THING(bhvWmhGear, OBJ_LIST_SURFACE, 9000, bhv_wmh_gear_loop);
PLATFORM(bhvWmhHoist, wmh_hoist_collision, 1500, 9000, bhv_wmh_hoist_loop);
PLATFORM(bhvWmhLift, wmh_lift_collision, 1500, 9000, bhv_wmh_lift_loop);
THING(bhvWmhPumpkin, OBJ_LIST_SURFACE, 14000, bhv_wmh_pumpkin_loop);
THING(bhvWmhDebris, OBJ_LIST_UNIMPORTANT, 6000, bhv_wmh_debris_loop);
THING(bhvWmhHayBale, OBJ_LIST_SURFACE, 9000, bhv_wmh_hay_bale_loop);
THING(bhvWmhBaleCart, OBJ_LIST_DEFAULT, 100, bhv_wmh_bale_cart_loop);
THING(bhvWmhRollingBale, OBJ_LIST_GENACTOR, 9000, bhv_wmh_rolling_bale_loop);
THING(bhvWmhWind, OBJ_LIST_DEFAULT, 100, bhv_wmh_wind_loop);
THING(bhvWmhLeafFall, OBJ_LIST_DEFAULT, 100, bhv_wmh_leaf_fall_loop);
THING(bhvWmhLeaf, OBJ_LIST_UNIMPORTANT, 6000, bhv_wmh_leaf_loop);
THING(bhvWmhCrow, OBJ_LIST_DEFAULT, 9000, bhv_wmh_crow_loop);
