// Logic of Midnight Carnival's own objects. Their behavior scripts are in behaviors.c, placement in expansion/levels/mnc.
#include <libultraship.h>
#include "sm64.h"
#include "types.h"
#include "behavior_data.h"
#include "object_constants.h"
#include "object_fields.h"
#include "engine/math_util.h"
#include "engine/surface_load.h"
#include "engine/behavior_script.h"
#include "game/object_helpers.h"
#include "game/object_list_processor.h"
#include "levels/mnc/mnc_assets.h"
#include "levels/mnc/objects.h"

#define o gCurrentObject

static const Collision sMncNoCollision[] = { COL_INIT(), COL_VERTEX_INIT(0), COL_TRI_STOP(), COL_END() };

// By model id - 3: MODEL_LEVEL_GEOMETRY_03 and so on.
static const Collision *const sMncCollisions[] = {
    NULL,                     // 03 wheel: only its gondolas are solid
    mnc_gondola_collision,    // 04
    mnc_gondola_blue_collision, // 05
    mnc_carousel_collision,   // 06
    mnc_horse_collision,      // 07
    NULL,                     // 08 puck
    mnc_bell_collision,       // 09
    mnc_pad_collision,        // 0A
    mnc_cart_collision,       // 0B
    NULL,                     // 0C balloon
    mnc_trapeze_collision,    // 0D
    NULL,                     // 0E spotlight
    mnc_horse_dark_collision, // 0F
};

void bhv_mnc_scenery_init(void) {
    s32 i = o->oBehParams2ndByte - 3;
    const Collision *col = (i >= 0 && i < ARRAY_COUNT(sMncCollisions)) ? sMncCollisions[i] : NULL;
    o->collisionData = (void *) (col != NULL ? col : sMncNoCollision);
}
