#include "sm64.h"
#include "object_constants.h"
#include "object_fields.h"
#include "engine/math_util.h"
#include "engine/surface_load.h"
#include "game/camera.h"
#include "game/level_update.h"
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

/**
 * The camera of area 1 circles outside Mario and looks at the cake. Behind something big (between it and the cake) it would
 * sit inside that thing, so there it follows Mario instead, until he comes out on the other side.
 */
static const struct {
    f32 x, z, radius, top;
} sBigThings[] = {
    { 900, -6450, 960, 640 },   // teacup
    { 4000, -4100, 930, 1100 }, // gingerbread house
    { 5350, 700, 1000, 1100 },  // the big scoop
    { 6490, 2107, 520, 880 },   { 6743, -275, 520, 910 }, { 3900, 2350, 460, 520 }, // the small ones
    { 2450, 3850, 560, 700 },   // slice of cake
    { -6150, 1000, 560, 330 },  { -6750, 250, 600, 580 }, { -6850, -700, 600, 860 }, // bars of chocolate
    { -4784, 5115, 960, 850 },  { -4589, 5751, 960, 850 },  { -4395, 6387, 960, 850 }, // Swiss roll
};

/** Is there something big between Mario and a camera that stands in the direction (outX, outZ) from him? */
static s32 camera_would_be_inside(f32 outX, f32 outZ, f32 margin) {
    f32 *pos = gMarioState->pos;
    u32 i;

    for (i = 0; i < ARRAY_COUNT(sBigThings); i++) {
        f32 dx = sBigThings[i].x - pos[0], dz = sBigThings[i].z - pos[2], r = sBigThings[i].radius + margin;
        f32 along = dx * outX + dz * outZ, aside = dx * outZ - dz * outX;

        if (along > 0.0f && along < 1200.0f + r && aside > -r && aside < r && pos[1] + 100.0f < sBigThings[i].top
            && dx * dx + dz * dz > sBigThings[i].radius * sBigThings[i].radius * 0.6f) { // not when he is inside
            return TRUE;
        }
    }
    return FALSE;
}

/** In the tunnel of the Swiss roll: 17 degrees from the z axis, 1990 long. */
static s32 mario_is_in_swiss_roll(f32 margin) {
    f32 x = gMarioState->pos[0] + 4589.0f, z = gMarioState->pos[2] - 5751.0f; // from its middle

    return gMarioState->pos[1] < 650.0f && ABS(x * 0.292f + z * 0.956f) < 1000.0f + margin && ABS(x * 0.956f - z * 0.292f) < 720.0f;
}

void bhv_sss_lakitu_loop(void) {
    f32 *pos = gMarioState->pos;
    s16 outward = atan2s(pos[2] - gCamera->areaCenZ, pos[0] - gCamera->areaCenX);
    s16 yaw = atan2s(gCamera->pos[2] - pos[2], gCamera->pos[0] - pos[0]); // C buttons and running turn it away from "outward"

    // Only the area's own mode is changed; swimming, cannons and C-up have theirs, and camera_course_processing does the rest.
    if (gCamera->defMode == CAMERA_MODE_RADIAL) {
        if (mario_is_in_swiss_roll(0.0f) || camera_would_be_inside(sins(outward), coss(outward), 70.0f)
            || (o->oTimer > 60 && camera_would_be_inside(sins(yaw), coss(yaw), 0.0f))) {
            gCamera->defMode = gLakituState.defMode = CAMERA_MODE_FREE_ROAM;
            if (gCamera->mode == CAMERA_MODE_RADIAL && gCamera->cutscene == 0) {
                set_camera_mode(gCamera, CAMERA_MODE_FREE_ROAM, 30); // quicker than the usual two seconds
            }
            o->oTimer = 0;
        }
    } else if (o->oTimer > 45 && !mario_is_in_swiss_roll(150.0f) && !camera_would_be_inside(sins(outward), coss(outward), 220.0f)
               && !camera_would_be_inside(sins(outward + DEGREES(35)), coss(outward + DEGREES(35)), 0.0f)
               && !camera_would_be_inside(sins(outward - DEGREES(35)), coss(outward - DEGREES(35)), 0.0f)) {
        gCamera->defMode = gLakituState.defMode = CAMERA_MODE_RADIAL;
        o->oTimer = 0;
    }
}
