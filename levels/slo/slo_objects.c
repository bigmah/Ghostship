#include <libultraship.h>
#include "sm64.h"
#include "types.h"
#include "object_constants.h"
#include "object_fields.h"
#include "game/object_helpers.h"
#include "game/object_list_processor.h"
#include "slo_assets.h"
#include "slo_objects.h"

#define o gCurrentObject

static const Collision *const sSloFixtures[] = {
    slo_gear_ring_collision, slo_gear_steps_collision, slo_mobile_collision,        slo_comet_collision,   slo_star_switch_collision,
    slo_core_gear_collision, slo_core_piston_collision, slo_core_pendulum_collision, slo_core_wheel_collision,
};

void bhv_slo_fixture_init(void) {
    o->collisionData = (void *) sSloFixtures[(o->oBehParams >> 16) & 0xFF];
}
