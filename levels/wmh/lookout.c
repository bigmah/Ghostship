// Looks after the camera of Windmill Hollow, and after one enemy. The valley's own (radial round the mill, 1000 behind Mario) does most of the work; this object helps
// where something stands in its way: it thins out trees, and holds a better shot on a few stretches of road. Script: behaviors.c.
#include "sm64.h"
#include "model_ids.h"
#include "behavior_data.h"
#include "object_constants.h"
#include "object_fields.h"
#include "engine/behavior_script.h"
#include "engine/math_util.h"
#include "game/area.h"
#include "game/camera.h"
#include "game/game_init.h"
#include "game/level_update.h"
#include "game/mario.h"
#include "game/object_helpers.h"
#include "game/object_list_processor.h"
#include "cc_objects.h"
#include "wmh_models.h"
#include "wmh_objects.h"

#define o gCurrentObject

#define MILL_X 0.0f
#define MILL_Z -1300.0f
#define STONE_X -380.0f
#define STONE_Z -5980.0f

/* ---- trees --------------------------------------------------------------------------------------------------------------------------- *
 * Trees are bhvTree, billboards that Mario can climb, or bhvWmhAppleTree. When a crown stands between the camera and him, or fills the picture, it
 * fades in three steps and comes back afterwards. Its trunk stays climbable.                                                              */
static const struct {
    s16 model[3];
    f32 half, low, high; // the crown
} sTrees[] = {
    { { MODEL_WMH_TREE_ORANGE, MODEL_WMH_TREE_ORANGE_A, MODEL_WMH_TREE_ORANGE_B }, 370, 170, 830 },
    { { MODEL_WMH_TREE_CRIMSON, MODEL_WMH_TREE_CRIMSON_A, MODEL_WMH_TREE_CRIMSON_B }, 370, 170, 830 },
    { { MODEL_WMH_TREE_GOLD, MODEL_WMH_TREE_GOLD_A, MODEL_WMH_TREE_GOLD_B }, 370, 170, 830 },
    { { MODEL_WMH_POPLAR, MODEL_WMH_POPLAR_A, MODEL_WMH_POPLAR_B }, 220, 100, 1060 },
    { { MODEL_WMH_APPLE_TREE, MODEL_WMH_APPLE_TREE_A, MODEL_WMH_APPLE_TREE_B }, 220, 120, 440 },
};

#define oKind OBJECT_FIELD_S32(0x1B) // index + 1; -1: not one of these
#define oThin OBJECT_FIELD_S32(0x1C) // 0 whole ... THIN_MAX gone, two frames for each step
#define THIN_MAX 7

static f32 dot(Vec3f a, Vec3f b) {
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
}

/* How much of the picture something covers in one direction, 0..1. */
static f32 overlap(f32 a, f32 half, f32 frame) {
    f32 lo = MAX(a - half, -frame), hi = MIN(a + half, frame);
    return MAX(hi - lo, 0.0f) / (2.0f * frame);
}

static void look_after_trees(s32 which, const BehaviorScript *behavior) {
    struct ObjectNode *list = &gObjectLists[which];
    struct Object *tree;
    const BehaviorScript *trees = segmented_to_virtual(behavior);
    f32 *eye = gLakituState.pos;
    Vec3f f, r, u, v;
    f32 d, l, k;
    s32 i;

    f[0] = gMarioState->pos[0] - eye[0];
    f[1] = gMarioState->pos[1] + 80.0f - eye[1];
    f[2] = gMarioState->pos[2] - eye[2];
    d = sqrtf(f[0] * f[0] + f[1] * f[1] + f[2] * f[2]);
    l = sqrtf(f[0] * f[0] + f[2] * f[2]);
    if (d < 100.0f || l < 10.0f) {
        return;
    }
    for (i = 0; i < 3; i++) {
        f[i] /= d;
    }
    l /= d;
    vec3f_set(r, -f[2] / l, 0.0f, f[0] / l);
    vec3f_cross(u, r, f);
    for (tree = (struct Object *) list->next; tree != (struct Object *) list; tree = (struct Object *) tree->header.next) {
        s32 hide = FALSE, level;

        if (tree->behavior != trees || tree->activeFlags == ACTIVE_FLAG_DEACTIVATED) {
            continue;
        }
        if (tree->oKind == 0) {
            tree->oKind = -1;
            for (i = 0; i < (s32) ARRAY_COUNT(sTrees); i++) {
                if (tree->header.gfx.sharedChild == gLoadedGraphNodes[sTrees[i].model[0]]) {
                    tree->oKind = i + 1;
                }
            }
        }
        if (tree->oKind < 0) {
            continue;
        }
        i = tree->oKind - 1;
        v[0] = tree->oPosX - eye[0];
        v[1] = tree->oPosY + (sTrees[i].low + sTrees[i].high) * 0.5f - eye[1];
        v[2] = tree->oPosZ - eye[2];
        k = dot(v, f); // how far in front of the camera
        if (k > -160.0f && k < d - 130.0f) {
            f32 x = dot(v, r), y = dot(v, u), half = sTrees[i].half, tall = (sTrees[i].high - sTrees[i].low) * 0.5f;
            f32 slack = tree->oThin > 0 ? 70.0f : 0.0f; // doesn't flicker at the edge

            hide = absf(x) < half + 40.0f * k / d + slack && absf(y) < tall + 90.0f * k / d + slack;
            if (k < 260.0f) { // the camera flies through it
                hide = absf(x) < half + 90.0f && absf(y) < tall + 120.0f;
            } else if (!hide && overlap(x, half, 0.55f * k) * overlap(y, tall, 0.41f * k) > (tree->oThin > 0 ? 0.16f : 0.24f)) {
                hide = TRUE;
            }
        }
        level = tree->oThin;
        level = CLAMP(level + (hide ? (k < 500.0f ? 2 : 1) : -1), 0, THIN_MAX);
        if (level != tree->oThin || level > 0) {
            tree->oThin = level;
            if (level >= THIN_MAX - 1 && k < 700.0f) { // right in front of the lens: nothing is left of it
                tree->header.gfx.node.flags |= GRAPH_RENDER_INVISIBLE;
            } else {
                tree->header.gfx.node.flags &= ~GRAPH_RENDER_INVISIBLE;
                tree->header.gfx.sharedChild = gLoadedGraphNodes[sTrees[i].model[level < 2 ? 0 : level < 4 ? 1 : 2]];
            }
        }
    }
}

/* ---- shots ---------------------------------------------------------------------------------------------------------------------------- *
 * On these stretches the camera stands somewhere else than the valley's own. It walks round Mario to get there and back, so it never cuts
 * through him or jumps.                                                                                                                  */
enum { BESIDE, OUTWARD, ROUND };

static const struct {
    s16 x0, y0, z0, x1, y1, z1; // where Mario is
    s16 kind;
    s16 a, b, high; // BESIDE: the camera stands at (a, b) from him. OUTWARD: b away from the mill. ROUND: b away from the middle of the zone
} sShots[] = {
    // the west road along the patch: big pumpkins on the valley side
    { -3520, 100, 40, -2750, 430, 560, BESIDE, -560, 780, 440 },
    { -3790, 100, -2350, -3040, 430, 40, BESIDE, -80, 940, 470 },
    // the pool: the valley's camera would stand in the waterfall; from here one looks at it
    { 4230, -400, -6640, 6350, 800, -5120, BESIDE, 260, 940, 650 },
    // between the maze and the hill: behind Mario when he goes north, not in the corn
    { -3300, 100, -4860, -1300, 430, -2350, BESIDE, -330, 890, 480 },
    // the plank bridge: the valley's camera would fly through the water wheel; from here the wheel is in the picture
    { 3480, 180, -420, 5060, 480, 300, BESIDE, 520, 790, 420 },
    // the yard between barn and river: the barn on the valley side
    { 3270, 150, 1200, 5680, 430, 4620, BESIDE, -190, -960, 740 },
    // the balloon's landing stage: the dome of the silo on the outer side
    { 4950, 1440, 1330, 5560, 1760, 2300, BESIDE, 540, 830, 440 },
    // the stubble field with its bales
    { 1700, 150, 2700, 3270, 560, 4450, OUTWARD, 0, 860, 720 },
    // under the Old Stone
    { -1900, 200, -7100, 1140, 700, -4860, ROUND, 0, 940, 470 },
    // out of the covered bridge, to the foot of the hill
    { -420, 200, 1250, 2150, 440, 2150, OUTWARD, 0, 640, 760 },
};
#define HOME_DIST 1010.0f // the valley's camera
#define HOME_HIGH 330.0f

#define oShot     OBJECT_FIELD_S32(0x1B) // index + 1, 0: none, -1: on its way back
#define oEyeY     OBJECT_FIELD_F32(0x1C) // Mario's height, smoothed: jumps don't shake the picture
#define oArrival  OBJECT_FIELD_S32(0x1D) // the picture of the whole valley at the start: 1 while it is held
#define oEyeYaw   OBJECT_FIELD_S32(0x1E)
#define oEyeDist  OBJECT_FIELD_F32(0x1F)
#define oEyeHigh  OBJECT_FIELD_F32(0x20)

static s32 in_zone(s32 i, f32 *p, f32 slack) {
    return p[0] > sShots[i].x0 - slack && p[0] < sShots[i].x1 + slack && p[1] > sShots[i].y0 && p[1] < sShots[i].y1
        && p[2] > sShots[i].z0 - slack && p[2] < sShots[i].z1 + slack;
}

static void hold_shots(void) {
    f32 *p = gMarioState->pos;
    f32 floor = gMarioState->floorHeight;
    f32 y = p[1] - floor > 600.0f ? p[1] - 300.0f : floor + 0.4f * (p[1] - floor);
    f32 dx, dz, dist = HOME_DIST, high = HOME_HIGH;
    s16 yaw, turn;
    s32 i = o->oShot - 1, was = o->oShot;

    if (i < 0 || !in_zone(i, p, 60.0f)) {
        for (i = 0; i < (s32) ARRAY_COUNT(sShots) && !in_zone(i, p, 0.0f); i++) {
        }
        o->oShot = i < (s32) ARRAY_COUNT(sShots) ? i + 1 : was != 0 ? -1 : 0;
    }
    if (o->oShot == 0) {
        return;
    }
    if (was == 0) { // starts from where the camera is
        dx = gLakituState.pos[0] - p[0];
        dz = gLakituState.pos[2] - p[2];
        o->oEyeYaw = atan2s(dz, dx);
        o->oEyeDist = sqrtf(dx * dx + dz * dz);
        o->oEyeHigh = gLakituState.pos[1] - y;
        o->oEyeY = y;
    }
    dx = p[0] - MILL_X;
    dz = p[2] - MILL_Z;
    if (o->oShot > 0) {
        high = sShots[i].high;
        dist = sShots[i].b;
        if (sShots[i].kind == BESIDE) {
            dx = sShots[i].a;
            dz = sShots[i].b;
            dist = sqrtf(dx * dx + dz * dz);
        } else if (sShots[i].kind == ROUND) {
            dx = p[0] - (sShots[i].x0 + sShots[i].x1) * 0.5f;
            dz = p[2] - (sShots[i].z0 + sShots[i].z1) * 0.5f;
        }
    }
    yaw = atan2s(dz, dx);
    turn = yaw - (s16) o->oEyeYaw;
    if (o->oShot < 0 && turn > -0x500 && turn < 0x500) { // nearly home: the valley's camera takes over
        o->oShot = 0;
        return;
    }
    o->oEyeYaw = (s16) (o->oEyeYaw + CLAMP(turn / 11, -0x320, 0x320));
    o->oEyeDist += (dist - o->oEyeDist) * 0.08f;
    o->oEyeHigh += (high - o->oEyeHigh) * 0.08f;
    o->oEyeY += (y - o->oEyeY) * 0.2f;
    cc_camera_hold(p[0] + o->oEyeDist * sins(o->oEyeYaw), o->oEyeY + o->oEyeHigh, p[2] + o->oEyeDist * coss(o->oEyeYaw), p[0], o->oEyeY + 130.0f, p[2], 14);
}

/* When Mario drops into the valley, the first picture shows all of it, with the mill in the middle; then the camera comes down to him. */
static void arrival(void) {
    u32 action = gMarioState->action;

    if (o->oTimer < 3 && action == ACT_SPAWN_SPIN_AIRBORNE) {
        o->oArrival = 1;
    }
    if (o->oArrival == 0) {
        return;
    }
    if (o->oTimer > 118 || (action != ACT_SPAWN_SPIN_AIRBORNE && action != ACT_SPAWN_SPIN_LANDING && (gPlayer1Controller->stickMag > 8.0f || gPlayer1Controller->buttonPressed))) {
        o->oArrival = 0;
        return;
    }
    cc_camera_hold(480.0f, 1500.0f, 7000.0f, 0.0f, 2200.0f, -1300.0f, o->oTimer < 60 ? 0 : 45);
}

/* Whoever Chuckya holds is moved without regard to walls: next to a cliff he would hold Mario inside of it and let him drop out of the
 * world. So he keeps his distance from the cliffs, the hill and the Old Stone.                                                          */
static void keep_chuckya(void) {
    struct Object *c = cur_obj_nearest_object_with_behavior(bhvChuckya);
    f32 dx, dz, l;

    if (c == NULL) {
        return;
    }
    c->oPosX = CLAMP(c->oPosX, -1500.0f, 2300.0f);
    c->oPosZ = CLAMP(c->oPosZ, -6550.0f, -4300.0f);
    dx = c->oPosX - MILL_X;
    dz = c->oPosZ - MILL_Z;
    l = sqrtf(dx * dx + dz * dz);
    if (l < 3260.0f) {
        c->oPosX = MILL_X + dx / l * 3260.0f;
        c->oPosZ = MILL_Z + dz / l * 3260.0f;
    }
    dx = c->oPosX - STONE_X;
    dz = c->oPosZ - STONE_Z;
    l = sqrtf(dx * dx + dz * dz) + 0.01f;
    if (l < 860.0f) {
        c->oPosX = STONE_X + dx / l * 860.0f;
        c->oPosZ = STONE_Z + dz / l * 860.0f;
    }
}

void bhv_wmh_lookout_loop(void) {
    keep_chuckya();
    look_after_trees(OBJ_LIST_POLELIKE, bhvTree);
    look_after_trees(OBJ_LIST_DEFAULT, bhvWmhAppleTree);
    hold_shots();
    arrival();
}
