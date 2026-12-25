#define OBJECT_FIELDS_INDEX_DIRECTLY // has to be first: turns oFoo into a field index

#include "sm64.h"

#include "object_constants.h"
#include "game/object_list_processor.h"
#include "game/object_helpers.h"
#include "engine/surface_load.h"
#include "behavior_macros.h"
#include "levels/slo/slo_objects.h"
#include "levels/slo/slo_assets.h"

#define SLO_FLAGS (OBJ_FLAG_COMPUTE_DIST_TO_MARIO | OBJ_FLAG_UPDATE_GFX_POS_AND_ANGLE)

// Something solid that moves: `loop` publishes its motion, then the collision is loaded at the new place.
#define SLO_MACHINE(name, collision, colDist, drawDist, init, loop)                                                     \
    const BehaviorScript name[] = {                                                                                     \
        BEGIN(OBJ_LIST_SURFACE),                                                                                        \
        OR_INT(oFlags, SLO_FLAGS),                                                                                      \
        LOAD_COLLISION_DATA(collision),                                                                                 \
        SET_FLOAT(oCollisionDistance, colDist),                                                                         \
        SET_FLOAT(oDrawingDistance, drawDist),                                                                          \
        SET_HOME(),                                                                                                     \
        CALL_NATIVE(init),                                                                                              \
        BEGIN_LOOP(),                                                                                                   \
            CALL_NATIVE(loop),                                                                                          \
            CALL_NATIVE(load_object_collision_model),                                                                   \
        END_LOOP(),                                                                                                     \
    }

// Something to look at, or a manager without a model.
#define SLO_THING(name, list, drawDist, init, loop)                                                                     \
    const BehaviorScript name[] = {                                                                                     \
        BEGIN(list),                                                                                                    \
        OR_INT(oFlags, SLO_FLAGS),                                                                                      \
        SET_FLOAT(oDrawingDistance, drawDist),                                                                          \
        SET_HOME(),                                                                                                     \
        CALL_NATIVE(init),                                                                                              \
        BEGIN_LOOP(),                                                                                                   \
            CALL_NATIVE(loop),                                                                                          \
        END_LOOP(),                                                                                                     \
    }

static void slo_no_init(void) {
}

SLO_MACHINE(bhvSloGearRing, slo_gear_ring_collision, 3600, 30000, slo_no_init, bhv_slo_gear_ring_loop);
SLO_MACHINE(bhvSloGearSteps, slo_gear_steps_collision, 3600, 30000, slo_no_init, bhv_slo_gear_steps_loop);
SLO_MACHINE(bhvSloClockHand, slo_clock_hand_collision, 3600, 30000, slo_no_init, bhv_slo_clock_hand_loop);
SLO_MACHINE(bhvSloMobileWorld, slo_world_0_collision, 1500, 30000, bhv_slo_mobile_world_init, bhv_slo_mobile_world_loop);
SLO_MACHINE(bhvSloMoonlet, slo_moonlet_collision, 1500, 30000, slo_no_init, bhv_slo_moonlet_loop);
SLO_MACHINE(bhvSloComet, slo_comet_collision, 2500, 30000, bhv_slo_comet_init, bhv_slo_comet_loop);
SLO_MACHINE(bhvSloStarSwitch, slo_star_switch_collision, 1500, 20000, slo_no_init, bhv_slo_star_switch_loop);
SLO_MACHINE(bhvSloCoreGear, slo_core_gear_collision, 1500, 9000, slo_no_init, bhv_slo_core_gear_loop);
SLO_MACHINE(bhvSloCorePiston, slo_core_piston_collision, 2500, 9000, slo_no_init, bhv_slo_core_piston_loop);
SLO_MACHINE(bhvSloCorePendulum, slo_core_pendulum_collision, 1500, 9000, bhv_slo_core_pendulum_init, bhv_slo_core_pendulum_loop);
SLO_MACHINE(bhvSloCoreWheel, slo_core_wheel_collision, 2500, 9000, slo_no_init, bhv_slo_core_wheel_loop);
SLO_MACHINE(bhvSloCoreCog, slo_core_cog_collision, 1800, 9000, bhv_slo_core_cog_init, bhv_slo_core_cog_loop);

SLO_THING(bhvSloMobile, OBJ_LIST_SPAWNER, 30000, slo_no_init, bhv_slo_mobile_loop); // before the worlds that follow it
SLO_THING(bhvSloConstellation, OBJ_LIST_DEFAULT, 20000, bhv_slo_constellation_init, bhv_slo_constellation_loop);
SLO_THING(bhvSloLightLine, OBJ_LIST_DEFAULT, 20000, slo_no_init, bhv_slo_light_line_loop);
SLO_THING(bhvSloMeteorShower, OBJ_LIST_DEFAULT, 20000, slo_no_init, bhv_slo_meteor_shower_loop);
SLO_THING(bhvSloMeteor, OBJ_LIST_GENACTOR, 20000, slo_no_init, bhv_slo_meteor_loop);
SLO_THING(bhvSloMeteorMark, OBJ_LIST_DEFAULT, 20000, slo_no_init, bhv_slo_meteor_mark_loop);
SLO_THING(bhvSloMoonGoomba, OBJ_LIST_DEFAULT, 9000, slo_no_init, bhv_slo_moon_goomba_loop); // after its Goomba
SLO_THING(bhvSloPendulumRod, OBJ_LIST_DEFAULT, 9000, slo_no_init, slo_no_init); // moved by the pendulum
SLO_THING(bhvSloHeartGlow, OBJ_LIST_DEFAULT, 9000, slo_no_init, bhv_slo_heart_glow_loop);
SLO_THING(bhvSloEmber, OBJ_LIST_UNIMPORTANT, 20000, slo_no_init, bhv_slo_ember_loop);
SLO_THING(bhvSloHeartDrop, OBJ_LIST_DEFAULT, 9000, slo_no_init, bhv_slo_heart_drop_loop);
SLO_THING(bhvSloSun, OBJ_LIST_DEFAULT, 30000, slo_no_init, bhv_slo_sun_loop);
SLO_THING(bhvSloHalo, OBJ_LIST_DEFAULT, 30000, slo_no_init, slo_no_init); // moved by the sun
SLO_THING(bhvSloTurner, OBJ_LIST_DEFAULT, 30000, slo_no_init, bhv_slo_turner_loop);
SLO_THING(bhvSloLaunchStar, OBJ_LIST_DEFAULT, 20000, bhv_slo_launch_star_init, bhv_slo_launch_star_loop);
SLO_THING(bhvSloLaunchTop, OBJ_LIST_DEFAULT, 20000, slo_no_init, slo_no_init); // moved by the launch star
SLO_THING(bhvSloAir, OBJ_LIST_DEFAULT, 30000, slo_no_init, bhv_slo_air_loop);
SLO_THING(bhvSloPuff, OBJ_LIST_UNIMPORTANT, 9000, slo_no_init, bhv_slo_puff_loop);
SLO_THING(bhvSloWorld, OBJ_LIST_DEFAULT, 20000, slo_no_init, bhv_slo_world_loop);
