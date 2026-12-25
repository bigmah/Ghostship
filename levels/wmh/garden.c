// Small life of Windmill Hollow: smoke, spray, foam, eyes in the dark, and the apple trees. Scripts: behaviors.c.
#include "sm64.h"
#include "model_ids.h"
#include "behavior_data.h"
#include "object_constants.h"
#include "object_fields.h"
#include "audio/external.h"
#include "engine/behavior_script.h"
#include "engine/math_util.h"
#include "engine/surface_collision.h"
#include "game/behavior_actions.h"
#include "game/game_init.h"
#include "game/level_update.h"
#include "game/mario.h"
#include "game/object_helpers.h"
#include "game/object_list_processor.h"
#include "game/spawn_sound.h"
#include "wmh_models.h"
#include "wmh_objects.h"

#define o gCurrentObject

extern void obj_spawn_yellow_coins(struct Object *obj, s8 nCoins);

/* ---- smoke and spray ------------------------------------------------------------------------------------------------------------------- */
#define oGrow OBJECT_FIELD_F32(0x1B)
#define oLast OBJECT_FIELD_S32(0x1C)

/* Second parameter byte: 0 a chimney, 1 the foot of the waterfall. */
void bhv_wmh_smoke_loop(void) {
    s32 spray = o->oBehParams2ndByte;
    struct Object *p;

    if (o->oDistanceToMario > (spray ? 6500.0f : 5000.0f) || o->oTimer % (spray ? 7 : 30) != 0 || gObjectCounter > 480) {
        return;
    }
    p = spawn_object(o, MODEL_WMH_PUFF, bhvWmhPuff);
    if (spray) {
        p->oPosX += 640.0f * (random_float() - 0.5f);
        p->oPosZ += 160.0f * random_float();
        p->oVelY = 5.0f + 4.0f * random_float();
        p->oForwardVel = 3.0f;
        p->oMoveAngleYaw = random_u16() % 0x4000 - 0x2000;
        p->oGrow = 0.035f;
        p->oLast = 46;
        obj_scale(p, 1.5f + 0.8f * random_float());
    } else {
        p->oVelY = 3.4f;
        p->oForwardVel = 1.6f;
        p->oMoveAngleYaw = 0x4000 + random_u16() % 0x1000;
        p->oGrow = 0.010f;
        p->oLast = 120;
        obj_scale(p, 0.42f);
    }
}

void bhv_wmh_puff_loop(void) {
    o->oPosX += o->oForwardVel * sins(o->oMoveAngleYaw);
    o->oPosY += o->oVelY;
    o->oPosZ += o->oForwardVel * coss(o->oMoveAngleYaw);
    obj_scale(o, o->header.gfx.scale[0] + (o->oTimer < o->oLast ? o->oGrow : -0.05f));
    if (o->oTimer == o->oLast / 2) {
        cur_obj_set_model(MODEL_WMH_PUFF_THIN);
    }
    if (o->oTimer > o->oLast + 10 || o->header.gfx.scale[0] < 0.06f) {
        obj_mark_for_deletion(o);
    }
}

/* Rings of foam in the pool, one above the other. */
void bhv_wmh_foam_loop(void) {
    static const f32 size[3] = { 1.0f, 0.70f, 0.42f };
    static const s16 speed[3] = { 0x48, -0x90, 0x130 };
    s32 i = o->oBehParams2ndByte;

    o->oFaceAngleYaw += speed[i];
    o->oPosY = o->oHomeY + 3.0f * i + 1.5f * sins(o->oTimer * 0x300 + i * 0x5000);
    obj_scale(o, size[i] * (1.0f + 0.04f * sins(o->oTimer * 0x480 + i * 0x4000)));
}

/* A light round a lamp, that isn't quite steady. */
void bhv_wmh_glow_loop(void) {
    if (o->oDistanceToMario < 4000.0f) {
        s16 a = o->oTimer * 0x700 + (s32) o->oPosX * 0x35;
        obj_scale(o, 1.0f + 0.05f * sins(a) + 0.03f * sins(a * 3));
    }
}

/* Somebody looks out of the pumpkin's door, as long as nobody comes near. */
void bhv_wmh_eyes_loop(void) {
    s32 t = o->oTimer % 210;
    s32 out = t < 120 && !(t > 54 && t < 58) && !(t > 62 && t < 65) && o->oDistanceToMario > 620.0f && o->oDistanceToMario < 5000.0f;

    if (out) {
        cur_obj_unhide();
        o->oPosX = o->oHomeX + 7.0f * sins(o->oTimer * 0x200) * coss(o->oFaceAngleYaw);
    } else {
        cur_obj_hide();
    }
}

/* ---- apple trees --------------------------------------------------------------------------------------------------------------------------- *
 * A punch or a kick against the trunk, or a ground pound beside it, shakes apples down. The first time something else falls too.
 * Second parameter byte: 1-3 so many coins, 4 a goomba.                                                                                       */
enum { APPLE_TREE_STILL, APPLE_TREE_SHAKEN };

void bhv_wmh_apple_tree_loop(void) {
    struct MarioState *m = gMarioState;
    s32 loot = o->oBehParams2ndByte, i;
    s32 pound = m->action == ACT_GROUND_POUND_LAND && o->oDistanceToMario < 420.0f;
    s32 blow = (m->flags & (MARIO_PUNCHING | MARIO_KICKING | MARIO_TRIPPING)) && o->oDistanceToMario < 170.0f;

    cur_obj_push_mario_away_from_cylinder(34.0f, 200.0f);
    switch (o->oAction) {
        case APPLE_TREE_STILL:
            if ((pound || blow) && o->oTimer > 20) {
                o->oAction = APPLE_TREE_SHAKEN;
                cur_obj_play_sound_2(SOUND_ACTION_HIT);
            }
            break;

        case APPLE_TREE_SHAKEN:
            i = MAX(26 - o->oTimer, 0);
            o->oFaceAngleRoll = 0x26 * i * sins(o->oTimer * 0x3800);
            obj_scale_xyz(o, 1.0f + 0.0022f * i * sins(o->oTimer * 0x2C00), 1.0f - 0.0022f * i * sins(o->oTimer * 0x2C00), 1.0f);
            if (o->oTimer == 3 || o->oTimer == 7 || o->oTimer == 12) {
                s16 a = o->oAngleToMario + (o->oTimer - 7) * 0x700;
                struct Object *p = spawn_object_abs_with_rot(o, 0, MODEL_WMH_APPLE, bhvWmhApple, o->oPosX + 120.0f * sins(a), o->oPosY + 260.0f, o->oPosZ + 120.0f * coss(a), 0, a, 0);
                p->oMoveAngleYaw = a;
                p->oForwardVel = 3.0f;
                wmh_leaf_at(o->oPosX + 90.0f * sins(a + 0x4000), o->oPosY + 330.0f, o->oPosZ + 90.0f * coss(a + 0x4000), a, 5.0f, 60);
            }
            if (o->oTimer == 9 && !(o->oBehParams & 0xFF00)) {
                if (loot == 4) {
                    struct Object *g = spawn_object(o, MODEL_GOOMBA, bhvGoomba);
                    g->oPosY += 240.0f;
                    g->oPosX += 90.0f * sins(o->oAngleToMario + 0x3000);
                    g->oPosZ += 90.0f * coss(o->oAngleToMario + 0x3000);
                    g->oMoveAngleYaw = g->oFaceAngleYaw = o->oAngleToMario;
                } else if (loot > 0) {
                    o->oPosY += 240.0f;
                    obj_spawn_yellow_coins(o, loot);
                    o->oPosY -= 240.0f;
                }
                set_object_respawn_info_bits(o, 1);
                o->oBehParams |= 0x100;
            }
            if (o->oTimer > 75) {
                o->oFaceAngleRoll = 0;
                obj_scale(o, 1.0f);
                o->oAction = APPLE_TREE_STILL;
            }
            break;
    }
}

/* It bounces, rolls a little and lies there for a while. Whoever eats it feels better: one piece of the power meter. */
void bhv_wmh_apple_loop(void) {
    f32 floor;

    if (o->oAction == 0) {
        o->oVelY = MAX(o->oVelY - 2.6f, -40.0f);
        o->oPosX += o->oForwardVel * sins(o->oMoveAngleYaw);
        o->oPosZ += o->oForwardVel * coss(o->oMoveAngleYaw);
        o->oPosY += o->oVelY;
        o->oFaceAnglePitch += (s16) (o->oForwardVel * 0x120);
        floor = find_floor_height(o->oPosX, o->oPosY + 80.0f, o->oPosZ);
        if (o->oPosY < floor && o->oVelY < 0.0f) {
            o->oPosY = floor;
            if (o->oVelY < -8.0f) {
                cur_obj_play_sound_2(SOUND_OBJ_POUNDING1);
                o->oVelY *= -0.42f;
                o->oForwardVel = 5.0f;
            } else {
                o->oVelY = 0.0f;
                o->oForwardVel *= 0.9f;
                if (o->oForwardVel < 0.3f) {
                    o->oAction = 1;
                }
            }
        }
    }
    if (o->oDistanceToMario < 95.0f && o->oTimer + (o->oAction ? 30 : 0) > 22) {
        if (gMarioState->health < 0x880) {
            gMarioState->healCounter += 4;
        }
        play_sound(SOUND_MENU_EXIT_PIPE, gGlobalSoundSource);
        spawn_mist_particles_variable(3, 20, 4.0f);
        obj_mark_for_deletion(o);
    } else if (o->oAction == 1 && o->oTimer > 420) {
        if (o->oTimer % 2) {
            cur_obj_hide();
        } else {
            cur_obj_unhide();
        }
        if (o->oTimer > 460) {
            obj_mark_for_deletion(o);
        }
    }
}
