#include "sm64.h"
#include "object_constants.h"
#include "object_fields.h"
#include "engine/math_util.h"
#include "engine/surface_load.h"
#include "game/object_helpers.h"
#include "game/object_list_processor.h"
#include "levels/sss/objects.h"
#include "levels/sss/sss_assets.h"

#define o gCurrentObject

static const Collision *const sSolids[] = {
    [SSS_SOLID_RAFT] = sss_raft_collision,   [SSS_SOLID_MINT] = sss_mint_collision,     [SSS_SOLID_CANDLE] = sss_candle_collision,
    [SSS_SOLID_JELLY] = sss_jelly_collision, [SSS_SOLID_BUMPER] = sss_bumper_collision,
};

void bhv_sss_solid_init(void) {
    o->collisionData = (Collision *) sSolids[o->oBehParams2ndByte];
}

/** Flickers a little; turns slowly so that it never looks flat. */
void bhv_sss_flame_loop(void) {
    f32 flicker = sins(o->oTimer * 0x900 + (s16) o->oPosX * 77) * 0.06f + sins(o->oTimer * 0x1700) * 0.05f;

    obj_scale_xyz(o, 1.0f - flicker, 1.0f + flicker * 2.0f, 1.0f - flicker);
    o->oFaceAngleYaw += 0x200;
}
