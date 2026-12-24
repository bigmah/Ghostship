#include "sm64.h"
#include "game/object_list_processor.h"
#include "game/object_helpers.h"
#include "object_fields.h"
#include "wmh_assets.h"
#include "wmh_objects.h"

#define o gCurrentObject

// Collision and how far away it has to be loaded, by second parameter byte.
static const struct {
    const Collision *collision;
    f32 reach;
} sStillShapes[] = {
    { NULL, 0 },
    { wmh_gear_mid_collision, 1200 },
    { wmh_gear_great_collision, 1400 },
    { wmh_gear_pinion_collision, 1000 },
    { wmh_brake_wheel_collision, 1400 },
    { wmh_runner_stone_collision, 1200 },
    { wmh_hoist_collision, 1000 },
    { wmh_sails_collision, 2200 },
    { wmh_sail_plank_collision, 1200 },
    { wmh_wheel_collision, 1800 },
    { wmh_balloon_collision, 1200 },
    { wmh_maze_gate_collision, 1200 },
};

void bhv_wmh_still_init(void) {
    s32 shape = (o->oBehParams >> 16) & 0xFF;
    if (shape > 0 && shape < ARRAY_COUNT(sStillShapes)) {
        o->collisionData = (void *) sStillShapes[shape].collision;
        o->oCollisionDistance = sStillShapes[shape].reach;
    }
    o->oDrawingDistance = 25000.0f;
}
