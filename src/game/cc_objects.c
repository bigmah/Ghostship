#include <libultraship.h>
#include "sm64.h"
#include "types.h"
#include "behavior_data.h"
#include "model_ids.h"
#include "geo_commands.h"
#include "surface_terrains.h"
#include "object_constants.h"
#include "object_fields.h"
#include "audio/external.h"
#include "engine/math_util.h"
#include "engine/surface_load.h"
#include "engine/behavior_script.h"
#include "game/area.h"
#include "game/behavior_actions.h"
#include "game/interaction.h"
#include "game/mario_step.h"
#include "game/obj_behaviors.h"
#include "game/object_helpers.h"
#include "game/object_list_processor.h"
#include "game/spawn_sound.h"
#include "cc_objects.h"

#define o gCurrentObject

// defined in src/game/behaviors/*.inc.c without a header prototype
extern void spawn_red_coin_cutscene_star(f32 x, f32 y, f32 z);
extern void spawn_orange_number(s8 behParam, s16 relX, s16 relY, s16 relZ);

/* ------------------------------------------------------------------ *
 * 1. Moving platform                                                   *
 *    oBehParams = 0xAABB00DD                                           *
 *      AA  speed in units/frame (0 -> 8)                               *
 *      BB  travel distance / 50 (1..255 -> 50..12750 units)            *
 *      DD  bit1 0x02: move vertically (default: along the placed yaw)  *
 *          bit2 0x04: only leaves home while Mario stands on it        *
 * ------------------------------------------------------------------ */
#define CC_PLAT_VERTICAL 0x02
#define CC_PLAT_ON_DEMAND 0x04

#define oCcPlatDist OBJECT_FIELD_F32(0x1B)
#define oCcPlatDir  OBJECT_FIELD_F32(0x1C)

static const Vtx cc_platform_vtx[] = {
    {{{-200,   0, -200}, 0, {0, 0}, {0x90, 0x60, 0x30, 0xFF}}},
    {{{ 200,   0, -200}, 0, {0, 0}, {0x90, 0x60, 0x30, 0xFF}}},
    {{{ 200,   0,  200}, 0, {0, 0}, {0x90, 0x60, 0x30, 0xFF}}},
    {{{-200,   0,  200}, 0, {0, 0}, {0x90, 0x60, 0x30, 0xFF}}},
    {{{-200, -60, -200}, 0, {0, 0}, {0x40, 0x28, 0x10, 0xFF}}},
    {{{ 200, -60, -200}, 0, {0, 0}, {0x40, 0x28, 0x10, 0xFF}}},
    {{{ 200, -60,  200}, 0, {0, 0}, {0x40, 0x28, 0x10, 0xFF}}},
    {{{-200, -60,  200}, 0, {0, 0}, {0x40, 0x28, 0x10, 0xFF}}},
};

static const Gfx cc_platform_dl[] = {
    gsDPPipeSync(),
    gsDPSetCombineMode(G_CC_SHADE, G_CC_SHADE),
    gsSPClearGeometryMode(G_LIGHTING),
    gsSPVertex(cc_platform_vtx, 8, 0),
    gsSP2Triangles(0, 2, 1, 0, 0, 3, 2, 0), // top
    gsSP2Triangles(4, 5, 6, 0, 4, 6, 7, 0), // bottom
    gsSP2Triangles(0, 1, 5, 0, 0, 5, 4, 0), // -Z
    gsSP2Triangles(3, 7, 6, 0, 3, 6, 2, 0), // +Z
    gsSP2Triangles(0, 4, 7, 0, 0, 7, 3, 0), // -X
    gsSP2Triangles(1, 2, 6, 0, 1, 6, 5, 0), // +X
    gsDPPipeSync(),
    gsSPSetGeometryMode(G_LIGHTING),
    gsSPEndDisplayList(),
};

const GeoLayout cc_platform_geo[] = {
    GEO_CULLING_RADIUS(500),
    GEO_OPEN_NODE(),
        GEO_DISPLAY_LIST(LAYER_OPAQUE, cc_platform_dl),
    GEO_CLOSE_NODE(),
    GEO_END(),
};

const Collision cc_platform_collision[] = {
    COL_INIT(),
    COL_VERTEX_INIT(8),
    COL_VERTEX(-200,   0, -200),
    COL_VERTEX( 200,   0, -200),
    COL_VERTEX( 200,   0,  200),
    COL_VERTEX(-200,   0,  200),
    COL_VERTEX(-200, -60, -200),
    COL_VERTEX( 200, -60, -200),
    COL_VERTEX( 200, -60,  200),
    COL_VERTEX(-200, -60,  200),
    COL_TRI_INIT(SURFACE_DEFAULT, 12),
    COL_TRI(0, 2, 1), COL_TRI(0, 3, 2), // top
    COL_TRI(4, 5, 6), COL_TRI(4, 6, 7), // bottom
    COL_TRI(0, 1, 5), COL_TRI(0, 5, 4), // -Z
    COL_TRI(3, 7, 6), COL_TRI(3, 6, 2), // +Z
    COL_TRI(0, 4, 7), COL_TRI(0, 7, 3), // -X
    COL_TRI(1, 2, 6), COL_TRI(1, 6, 5), // +X
    COL_TRI_STOP(),
    COL_END(),
};

void bhv_cc_moving_platform_loop(void) {
    s32 speedParam = (o->oBehParams >> 24) & 0xFF;
    f32 speed = speedParam != 0 ? speedParam : 8.0f;
    f32 range = o->oBehParams2ndByte * 50.0f;
    f32 prevX = o->oPosX;
    f32 prevY = o->oPosY;
    f32 prevZ = o->oPosZ;

    switch (o->oAction) {
        case 0: // waiting at one end
            if ((o->oBehParams & CC_PLAT_ON_DEMAND) && o->oCcPlatDist <= 0.0f
                && gMarioObject->platform != o) {
                o->oTimer = 0; // hold at home until boarded
            }
            if (o->oTimer > 30) {
                o->oCcPlatDir = (o->oCcPlatDist <= 0.0f) ? 1.0f : -1.0f;
                o->oAction = 1;
            }
            break;

        case 1: // travelling
            o->oCcPlatDist += speed * o->oCcPlatDir;
            if (o->oCcPlatDist >= range) {
                o->oCcPlatDist = range;
                o->oAction = 0;
            } else if (o->oCcPlatDist <= 0.0f) {
                o->oCcPlatDist = 0.0f;
                o->oAction = 0;
            }
            break;
    }

    if (o->oBehParams & CC_PLAT_VERTICAL) {
        o->oPosY = o->oHomeY + o->oCcPlatDist;
    } else {
        o->oPosX = o->oHomeX + o->oCcPlatDist * sins(o->oMoveAngleYaw);
        o->oPosZ = o->oHomeZ + o->oCcPlatDist * coss(o->oMoveAngleYaw);
    }

    // apply_platform_displacement() carries Mario by oVelX/oVelZ
    // (src/game/platform_displacement.c:121), so publish the real delta.
    o->oVelX = o->oPosX - prevX;
    o->oVelY = o->oPosY - prevY;
    o->oVelZ = o->oPosZ - prevZ;
}

/* ------------------------------------------------------------------ *
 * 2. "Collect N items" star                                            *
 *    Goal: oBehParams = 0xAABB0000, AA = star index, BB = group id     *
 *    Item: oBehParams = 0x00BB0000,                  BB = group id     *
 *    N is however many items with that group id are placed.            *
 * ------------------------------------------------------------------ */
#define oCcGoalTotal OBJECT_FIELD_S32(0x1B)
#define oCcGoalFound OBJECT_FIELD_S32(0x1C)

static struct ObjectHitbox sCcCollectItemHitbox = {
    /* interactType:      */ 0, // we test the collision ourselves
    /* downOffset:        */ 0,
    /* damageOrCoinValue: */ 0,
    /* health:            */ 0,
    /* numLootCoins:      */ 0,
    /* radius:            */ 100,
    /* height:            */ 100,
    /* hurtboxRadius:     */ 0,
    /* hurtboxHeight:     */ 0,
};

static struct Object *cc_find_goal(s32 group) {
    struct ObjectNode *list = &gObjectLists[OBJ_LIST_LEVEL];
    struct Object *obj = (struct Object *) list->next;

    while (obj != (struct Object *) list) {
        if (obj->activeFlags != ACTIVE_FLAG_DEACTIVATED
            && obj->behavior == segmented_to_virtual(bhvCcCollectGoal)
            && obj->oBehParams2ndByte == group) {
            return obj;
        }
        obj = (struct Object *) obj->header.next;
    }
    return NULL;
}

void bhv_cc_collect_item_loop(void) {
    struct Object *goal;

    obj_set_hitbox(o, &sCcCollectItemHitbox);
    o->oFaceAngleYaw += 0x400;

    if (o->oAction == 0) { // register with the goal exactly once
        goal = cc_find_goal(o->oBehParams2ndByte);
        if (goal != NULL) {
            goal->oCcGoalTotal++;
            o->oAction = 1;
        }
        return;
    }

    if (obj_check_if_collided_with_object(o, gMarioObject)) {
        goal = cc_find_goal(o->oBehParams2ndByte);
        if (goal != NULL) {
            goal->oCcGoalFound++;
            spawn_orange_number(goal->oCcGoalFound, 0, 0, 0);
        }
        play_sound(SOUND_MENU_COLLECT_SECRET, gGlobalSoundSource);
        spawn_mist_particles();
        obj_mark_for_deletion(o);
    }
}

void bhv_cc_collect_goal_loop(void) {
    struct Object *star;

    switch (o->oAction) {
        case 0:
            if (o->oTimer <= 5) { // give every item a chance to register
                break;
            }
            if (o->oCcGoalTotal == 0) {
                // area re-entered after the star had already been earned
                star = spawn_object_abs_with_rot(o, 0, MODEL_STAR, bhvStar, o->oPosX, o->oPosY,
                                                 o->oPosZ, 0, 0, 0);
                star->oBehParams = o->oBehParams;
                obj_mark_for_deletion(o);
            } else if (o->oCcGoalFound >= o->oCcGoalTotal) {
                o->oAction = 1;
            }
            break;

        case 1:
            if (o->oTimer > 2) {
                // star lands at the goal's own position; star index = AA
                spawn_red_coin_cutscene_star(o->oPosX, o->oPosY, o->oPosZ);
                spawn_mist_particles();
                obj_mark_for_deletion(o);
            }
            break;
    }
}

/* ------------------------------------------------------------------ *
 * 3. Star landing marker: OBJECT(MODEL_NONE, x,y,z, 0,0,0,             *
 *    starIdx << 24, bhvCcStarMarker). Called from spawn_default_star() *
 * ------------------------------------------------------------------ */
void cc_star_marker_override(f32 *x, f32 *y, f32 *z) {
    struct ObjectNode *list = &gObjectLists[OBJ_LIST_DEFAULT];
    struct Object *obj = (struct Object *) list->next;

    while (obj != (struct Object *) list) {
        if (obj->activeFlags != ACTIVE_FLAG_DEACTIVATED
            && obj->behavior == segmented_to_virtual(bhvCcStarMarker)
            && ((obj->oBehParams ^ o->oBehParams) & 0xFF000000) == 0) {
            *x = obj->oPosX;
            *y = obj->oPosY;
            *z = obj->oPosZ;
            return;
        }
        obj = (struct Object *) obj->header.next;
    }
}

/* ------------------------------------------------------------------ *
 * 4. Low (or high) gravity zone: OBJECT(MODEL_NONE, x,y,z, 0,0,0,      *
 *    0xAABB00DD, bhvCcGravityZone), an upright cylinder from y up      *
 *      AA  gravity in percent (60 -> jumps 1.7 times as high and far)  *
 *      BB  radius / 50                                                 *
 *      DD  height / 200, times 2 (bit 0 has to stay clear)             *
 *    Mario keeps the gravity he took off with until he lands.          *
 * ------------------------------------------------------------------ */
void bhv_cc_gravity_zone_loop(void) {
    f32 dx = gMarioObject->oPosX - o->oPosX;
    f32 dy = gMarioObject->oPosY - o->oPosY;
    f32 dz = gMarioObject->oPosZ - o->oPosZ;
    f32 radius = o->oBehParams2ndByte * 50.0f;

    if (dx * dx + dz * dz < radius * radius && dy > -50.0f && dy < (o->oBehParams & 0xFE) * 100.0f) {
        mario_set_zone_gravity(((o->oBehParams >> 24) & 0xFF) / 100.0f);
    }
}
