// Looks after the camera of Windmill Hollow, and after one enemy. The valley's own (radial round the mill, 1000 behind Mario) does most of the work; this object helps
// where something stands in its way: it thins out trees, looks round what hides Mario, and holds a better shot in some places. One per area. Script: behaviors.c.
#include "sm64.h"
#include "model_ids.h"
#include "behavior_data.h"
#include "object_constants.h"
#include "object_fields.h"
#include "surface_terrains.h"
#include "engine/behavior_script.h"
#include "engine/math_util.h"
#include "engine/surface_collision.h"
#include "engine/surface_load.h"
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
            } else if (!hide && overlap(x, half, 0.55f * k) * overlap(y, tall, 0.41f * k) > (k < 650.0f ? 0.15f : 0.24f) - (tree->oThin > 0 ? 0.07f : 0.0f)) {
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

/* ---- can the camera see him? ---------------------------------------------------------------------------------------------------------------- *
 * Looks along a line at everything solid. Seen from behind a surface isn't there, in the picture as well as here. Thin and low things don't
 * count (SURFACE_NO_CAM_COLLISION), bulky ones do (.._77, see `big` in things.py).                                                       */
static s32 in_the_way(struct SurfaceNode *node, const f32 *a, const f32 *b) {
    for (; node != NULL; node = node->next) {
        struct Surface *s = node->surface;
        f32 da = s->normal.x * a[0] + s->normal.y * a[1] + s->normal.z * a[2] + s->originOffset;
        f32 db = s->normal.x * b[0] + s->normal.y * b[1] + s->normal.z * b[2] + s->originOffset;
        const s16 *v[4] = { s->vertex1, s->vertex2, s->vertex3, s->vertex1 };
        f32 t, x, y, z;
        s32 i;

        if (da <= 0.0f || db >= 0.0f || ((s->flags & SURFACE_FLAG_NO_CAM_COLLISION) && s->type != SURFACE_NO_CAM_COLLISION_77) || s->type == SURFACE_INTANGIBLE) {
            continue;
        }
        t = da / (da - db);
        x = a[0] + (b[0] - a[0]) * t;
        y = a[1] + (b[1] - a[1]) * t;
        z = a[2] + (b[2] - a[2]) * t;
        for (i = 0; i < 3; i++) {
            f32 ex = v[i + 1][0] - v[i][0], ey = v[i + 1][1] - v[i][1], ez = v[i + 1][2] - v[i][2];
            f32 px = x - v[i][0], py = y - v[i][1], pz = z - v[i][2];

            if ((ey * pz - ez * py) * s->normal.x + (ez * px - ex * pz) * s->normal.y + (ex * py - ey * px) * s->normal.z < 0.0f) {
                break;
            }
        }
        if (i == 3) {
            return TRUE;
        }
    }
    return FALSE;
}

#define CELL(x) CLAMP((s32) ((x) + LEVEL_BOUNDARY_MAX) / CELL_SIZE, 0, NUM_CELLS - 1)

static s32 blocked(const f32 *a, const f32 *b) {
    s32 x0 = CELL(MIN(a[0], b[0])), x1 = CELL(MAX(a[0], b[0])), z0 = CELL(MIN(a[2], b[2])), z1 = CELL(MAX(a[2], b[2]));
    s32 x, z, i;

    for (z = z0; z <= z1; z++) {
        for (x = x0; x <= x1; x++) {
            for (i = 0; i < 3; i++) {
                if (in_the_way(gStaticSurfacePartition[z][x][i].next, a, b) || in_the_way(gDynamicSurfacePartition[z][x][i].next, a, b)) {
                    return TRUE;
                }
            }
        }
    }
    return FALSE;
}

#define AHEAD 11.0f // frames: about as long as it takes the camera to get anywhere
static Vec3f sAhead; // where he will be then, seen from where he is

/* He follows the ground, and a wall stops him: whoever runs against one doesn't get any further. */
static void look_ahead(void) {
    f32 *p = gMarioState->pos;
    Vec3f from = { p[0], p[1] + 80.0f, p[2] }, to = { p[0] + gMarioState->vel[0] * AHEAD, p[1] + 80.0f, p[2] + gMarioState->vel[2] * AHEAD };

    if (!(gMarioState->action & ACT_FLAG_AIR)) {
        f32 floor = find_floor_height(to[0], p[1] + 250.0f, to[2]);

        if (floor > p[1] - 250.0f) {
            to[1] = floor + 80.0f;
        }
    }
    if (blocked(from, to)) {
        vec3f_copy(to, from);
    }
    vec3f_set(sAhead, to[0] - from[0], to[1] - from[1], to[2] - from[2]);
}

/* 0: he can't be seen from there, 1: half of him, 2: all of him. soon: when he has run on for a moment, and the camera with him. */
static s32 sees(f32 x, f32 y, f32 z, s32 soon) {
    Vec3f p, eye = { x, y, z }, head, foot;

    vec3f_copy(p, gMarioState->pos);
    if (soon) {
        vec3f_add(p, sAhead);
        vec3f_add(eye, sAhead);
    }
    vec3f_set(head, p[0], p[1] + 140.0f, p[2]);
    vec3f_set(foot, p[0], p[1] + 45.0f, p[2]);
    return !blocked(eye, head) + !blocked(eye, foot);
}

/* ---- shots ---------------------------------------------------------------------------------------------------------------------------- *
 * On these stretches the camera stands somewhere else than the valley's own. It walks round Mario to get there and back, so it never cuts
 * through him or jumps. C-left and C-right turn it, C-down sends it further away, as everywhere. And wherever something solid hides Mario
 * for a moment, in a shot or out of it, the camera looks for the nearest place from which it can see him, and stays there until the first
 * one is free again.                                                                                                                      */
enum { BESIDE, OUTWARD, ROUND, AXIS, SHAFT };

static const struct {
    s16 x0, y0, z0, x1, y1, z1; // where Mario is
    s16 kind;
    s16 a, b, high; // BESIDE: the camera stands at (a, b) from him. OUTWARD: b away from the mill. ROUND: b away from the middle of the zone.
                    // AXIS: always at x = a, b south of him. SHAFT: inside the mill, along its wall: at the distance b from the
                    // axis, a degrees behind him when he runs
} sShots[] = {
    // the west road along the patch: big pumpkins on the valley side
    { -3520, 100, 40, -2750, 430, 560, BESIDE, -560, 780, 440 },
    { -3790, 100, -2350, -3040, 430, 40, BESIDE, -80, 940, 470 },
    // its west shore, this side of the flume
    { 3860, 0, -5800, 4440, 520, -5040, BESIDE, -620, 760, 420 },
    // the pool: the valley's camera would stand in the waterfall; from here one looks at it
    { 4230, -400, -6640, 6350, 800, -5120, BESIDE, 260, 940, 650 },
    // the path behind the waterfall: along the shelf, not through the water
    { 4330, 1240, -7060, 6180, 1700, -6530, BESIDE, -700, 210, 210 },
    // between the maze and the hill: behind Mario when he goes north, not in the corn
    { -3300, 100, -4860, -1300, 430, -2350, BESIDE, -330, 890, 480 },
    // the plank bridge: the valley's camera would fly through the water wheel; from here the wheel is in the picture
    { 3480, 180, -420, 5060, 480, 300, BESIDE, 520, 790, 420 },
    // up the west side of the barn: straight behind him, with the next thing to jump on in the picture
    { 3780, 430, 2100, 5180, 1440, 3950, BESIDE, -850, 420, 430 },
    // the yard between barn and river: the barn on the valley side
    { 3270, 150, 1200, 5680, 430, 4620, BESIDE, -190, -960, 740 },
    // the balloon's landing stage: the dome of the silo on the outer side
    { 4950, 1440, 1330, 5560, 1760, 2300, BESIDE, 540, 830, 440 },
    // the stubble field with its bales
    { 1700, 150, 2700, 3270, 560, 4450, OUTWARD, 0, 860, 720 },
    // under the Old Stone
    { -1900, 200, -7100, 1140, 700, -4860, ROUND, 0, 940, 470 },
    // from there up the first ramp: past the corner of the bridge's roof
    { -560, 200, 960, 560, 620, 1560, BESIDE, -440, 520, 330 },
    // the door of the mill: from the front
    { -330, 1500, -960, 330, 1800, 40, BESIDE, 130, 880, 400 },
    // the covered bridge and the place in front of it: under the roof
    { 380, 200, 1560, 1010, 600, 3450, AXIS, 700, 620, 215 },
    // area 2: stairs, landings and gallery. The camera looks in from outside; any further behind him, and it would look along the wall
    { -1400, -100, -1400, 1400, 3500, 1400, SHAFT, 14, 1990, 300 },
};
#define SHAFT_FROM 890.0f // the wheels in the middle have the usual camera

enum { NO_SHOT = 0, GOES_HOME = -1, LOOKS_ROUND = 100 };
#define oShot     OBJECT_FIELD_S32(0x1B) // index + 1, or one of these three
#define oEyeY     OBJECT_FIELD_F32(0x1C) // Mario's height, smoothed: jumps don't shake the picture
#define oArrival  OBJECT_FIELD_S32(0x1D) // the picture of the whole valley at the start: 1 while it is held
#define oEyeYaw   OBJECT_FIELD_S32(0x1E)
#define oEyeDist  OBJECT_FIELD_F32(0x1F)
#define oEyeHigh  OBJECT_FIELD_F32(0x20)
#define oTurn     OBJECT_FIELD_S32(0x21) // by C-left and C-right
#define oPeek     OBJECT_FIELD_S32(0x22) // looks round an obstacle: index into sPeeks
#define oHid      OBJECT_FIELD_S32(0x48) // grows while he can't be seen
#define oLift     OBJECT_FIELD_F32(0x49) // the ground under the camera pushes it up
#define oFree     OBJECT_FIELD_S32(0x4A) // frames since the first place is free again
#define oLead     OBJECT_FIELD_F32(0x1D) // SHAFT: -1..1, which way he runs (area 2 has no oArrival)
#define oLastYaw  OBJECT_FIELD_S32(0x4B) // SHAFT. This is oWallAngle: free as long as this object never asks for walls

struct Seat {
    s16 yaw;
    f32 dist, high;
};

/* Where to look for a free view, nearest first. */
static const struct {
    s16 turn;
    f32 near, high;
} sPeeks[] = {
    { 0, 1.0f, 0.0f },
    { 0x11C7, 1.0f, 0.0f }, { -0x11C7, 1.0f, 0.0f }, { 0x238E, 1.0f, 0.0f }, { -0x238E, 1.0f, 0.0f }, { 0, 0.8f, 330.0f },
    { 0x3555, 1.0f, 0.0f }, { -0x3555, 1.0f, 0.0f }, { 0x238E, 0.8f, 300.0f }, { -0x238E, 0.8f, 300.0f },
    { 0x471C, 0.9f, 0.0f }, { -0x471C, 0.9f, 0.0f }, { 0x471C, 0.8f, 300.0f }, { -0x471C, 0.8f, 300.0f },
    { 0x5FFF, 0.9f, 60.0f }, { -0x5FFF, 0.9f, 60.0f }, { 0, 0.5f, 60.0f }, { 0x7FFF, 0.8f, 100.0f },
};

static s32 sees_from(const struct Seat *seat, s32 peek, f32 y, s32 soon) {
    f32 *p = gMarioState->pos;
    s16 yaw = seat->yaw + sPeeks[peek].turn;
    f32 dist = seat->dist * sPeeks[peek].near;

    return sees(p[0] + dist * sins(yaw), y + seat->high + sPeeks[peek].high, p[2] + dist * coss(yaw), soon);
}

/* Finds out whether the camera has to look round something, and from where. */
static void look_round(const struct Seat *seat, f32 y) {
    s32 i, want, now, soon, had;

    look_ahead();
    o->oFree = o->oPeek != 0 && sees_from(seat, 0, y, FALSE) == 2 && sees_from(seat, 0, y, TRUE) == 2 ? o->oFree + 1 : 0;
    if (o->oFree > 24) {
        o->oPeek = o->oFree = 0;
    }
    now = sees_from(seat, o->oPeek, y, FALSE);
    soon = sees_from(seat, o->oPeek, y, TRUE);
    o->oHid = now == 0 || soon == 0 ? o->oHid + 5 : now + soon < 4 ? o->oHid + 1 : 0; // half of him: there is no hurry
    if (o->oHid < 25) {
        return;
    }
    o->oHid = 0;
    had = now == 0 || soon == 0 ? 0 : now + soon;
    for (want = 4; want >= 2 && want > had; want--) { // now and soon, all of him if possible, and better than it was
        for (i = 0; i < (s32) ARRAY_COUNT(sPeeks); i++) {
            now = sees_from(seat, i, y, FALSE);
            if (now > 0 && now + sees_from(seat, i, y, TRUE) >= want) {
                o->oPeek = i;
                return;
            }
        }
    }
}

static s32 in_zone(s32 i, f32 *p, f32 slack) {
    if ((sShots[i].kind == SHAFT) != o->oBehParams2ndByte || (sShots[i].kind == SHAFT && p[0] * p[0] + p[2] * p[2] < sqr(SHAFT_FROM - slack))) {
        return FALSE;
    }
    return p[0] > sShots[i].x0 - slack && p[0] < sShots[i].x1 + slack && p[1] > sShots[i].y0 && p[1] < sShots[i].y1
        && p[2] > sShots[i].z0 - slack && p[2] < sShots[i].z1 + slack;
}

static void shot_seat(s32 i, struct Seat *seat) {
    f32 *p = gMarioState->pos;
    f32 dx = p[0] - MILL_X, dz = p[2] - MILL_Z;

    seat->high = sShots[i].high;
    seat->dist = sShots[i].b;
    switch (sShots[i].kind) {
        case BESIDE:
            dx = sShots[i].a;
            dz = sShots[i].b;
            seat->dist = sqrtf(dx * dx + dz * dz);
            break;
        case ROUND:
            dx = p[0] - (sShots[i].x0 + sShots[i].x1) * 0.5f;
            dz = p[2] - (sShots[i].z0 + sShots[i].z1) * 0.5f;
            break;
        case AXIS:
            dx = sShots[i].a - p[0];
            dz = sShots[i].b;
            seat->dist = sqrtf(dx * dx + dz * dz);
            break;
        case SHAFT: {
            s16 yaw = atan2s(p[2], p[0]), step = yaw - (s16) o->oLastYaw;

            if (absi(step) > 0x18 && absi(step) < 0x600) {
                o->oLead = approach_f32_symmetric(o->oLead, step > 0 ? 1.0f : -1.0f, 0.05f);
            }
            o->oLastYaw = yaw;
            yaw -= (s16) (o->oLead * sShots[i].a * (0x10000 / 360.0f));
            dx = sShots[i].b * sins(yaw) - p[0];
            dz = sShots[i].b * coss(yaw) - p[2];
            seat->dist = sqrtf(dx * dx + dz * dz);
            break;
        }
    }
    seat->yaw = atan2s(dz, dx);
    if (gCameraMovementFlags & CAM_MOVE_ZOOMED_OUT) { // C-down
        seat->dist *= 1.4f;
        seat->high *= 1.4f;
    }
    // the same buttons turn the valley's own camera, which goes on underneath, and that one makes the sound
    if (gPlayer1Controller->buttonPressed & R_CBUTTONS) {
        o->oTurn = MIN(o->oTurn + 0x2000, 0x6000);
    }
    if (gPlayer1Controller->buttonPressed & L_CBUTTONS) {
        o->oTurn = MAX(o->oTurn - 0x2000, -0x6000);
    }
    seat->yaw += o->oTurn;
}

static void hold_shots(void) {
    f32 *p = gMarioState->pos;
    f32 floor = gMarioState->floorHeight;
    f32 y = p[1] - floor > 600.0f ? p[1] - 300.0f : floor + 0.4f * (p[1] - floor);
    f32 dx = gLakituState.goalPos[0] - p[0], dz = gLakituState.goalPos[2] - p[2], ex, ey, ez, lift;
    struct Seat seat;
    s16 turn;
    s32 i = o->oShot - 1, was = o->oShot, hurry;

    if (set_cam_angle(0) == CAM_ANGLE_MARIO || gCamera->cutscene != 0 || gCamera->mode == CAMERA_MODE_C_UP || gCamera->mode == CAMERA_MODE_INSIDE_CANNON) {
        o->oShot = NO_SHOT; // the player looks for himself
        o->oPeek = o->oTurn = o->oHid = 0;
        return;
    }
    // where the camera would be without any shot
    seat.yaw = atan2s(dz, dx);
    seat.dist = sqrtf(dx * dx + dz * dz);
    seat.high = gLakituState.goalPos[1] - y;

    if (i < 0 || i >= (s32) ARRAY_COUNT(sShots) || !in_zone(i, p, 60.0f)) {
        for (i = 0; i < (s32) ARRAY_COUNT(sShots) && !in_zone(i, p, 0.0f); i++) {
        }
        o->oTurn = 0;
        o->oShot = i < (s32) ARRAY_COUNT(sShots) ? i + 1 : was != NO_SHOT ? GOES_HOME : NO_SHOT;
        if (o->oShot > 0) {
            o->oPeek = 0;
        }
    }
    if (o->oShot > 0) {
        shot_seat(i, &seat);
    }
    if (o->oShot > 0 || gCamera->mode == CAMERA_MODE_RADIAL || gCamera->mode == CAMERA_MODE_WATER_SURFACE || gCamera->mode == CAMERA_MODE_BEHIND_MARIO) {
        look_round(&seat, y);
        if (o->oShot <= 0 && o->oPeek != 0) {
            o->oShot = LOOKS_ROUND;
        }
    } else {
        o->oPeek = 0;
    }
    if (o->oShot == NO_SHOT) {
        return;
    }
    if (was == NO_SHOT) { // starts from where the camera is
        dx = gLakituState.pos[0] - p[0];
        dz = gLakituState.pos[2] - p[2];
        o->oEyeYaw = atan2s(dz, dx);
        o->oEyeDist = sqrtf(dx * dx + dz * dz);
        o->oEyeHigh = gLakituState.pos[1] - y;
        o->oEyeY = y;
        o->oLift = 0.0f;
    }
    seat.yaw += sPeeks[o->oPeek].turn;
    seat.dist *= sPeeks[o->oPeek].near;
    seat.high += sPeeks[o->oPeek].high;
    turn = seat.yaw - (s16) o->oEyeYaw;
    if (o->oShot == GOES_HOME && turn > -0x500 && turn < 0x500) { // nearly home: the valley's camera takes over
        o->oShot = NO_SHOT;
        return;
    }
    // on its way past something it hurries
    hurry = sees(gLakituState.pos[0], gLakituState.pos[1], gLakituState.pos[2], FALSE) == 0;
    o->oEyeYaw = (s16) (o->oEyeYaw + (hurry ? CLAMP(turn / 6, -0x640, 0x640) : CLAMP(turn / 11, -0x320, 0x320)));
    o->oEyeDist += (seat.dist - o->oEyeDist) * (hurry ? 0.15f : 0.08f);
    o->oEyeHigh += (seat.high - o->oEyeHigh) * (hurry ? 0.15f : 0.08f);
    o->oEyeY += (y - o->oEyeY) * 0.2f;
    ex = p[0] + o->oEyeDist * sins(o->oEyeYaw);
    ey = o->oEyeY + o->oEyeHigh;
    ez = p[2] + o->oEyeDist * coss(o->oEyeYaw);
    lift = find_floor_height(ex, ey + 90.0f, ez) + 105.0f - ey;
    o->oLift += (MAX(lift, 0.0f) - o->oLift) * 0.2f;
    cc_camera_hold(ex, ey + o->oLift, ez, p[0], o->oEyeY + 130.0f, p[2], 14);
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
    if (o->oBehParams2ndByte == 0) { // the valley
        keep_chuckya();
        look_after_trees(OBJ_LIST_POLELIKE, bhvTree);
        look_after_trees(OBJ_LIST_DEFAULT, bhvWmhAppleTree);
        hold_shots();
        arrival();
    } else { // inside the mill
        hold_shots();
    }
}
