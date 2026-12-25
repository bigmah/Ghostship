// Midnight Carnival: what several of its objects share, plain scenery and confetti.
#include "levels/mnc/common.h"

s32 gMncShowState = 0;

static const Collision sMncNoCollision[] = { COL_INIT(), COL_VERTEX_INIT(0), COL_TRI_STOP(), COL_END() };

void mnc_set_collision(s32 model) {
    const Collision *col = sMncNoCollision;

    switch (model) {
        case MODEL_MNC_GONDOLA:
        case MODEL_MNC_GONDOLA_BLUE:
            col = mnc_gondola_collision;
            break;
        case MODEL_MNC_CAROUSEL:
            col = mnc_carousel_collision;
            break;
        case MODEL_MNC_HORSE:
        case MODEL_MNC_HORSE_DARK:
            col = mnc_horse_collision;
            break;
        case MODEL_MNC_PAD:
            col = mnc_pad_collision;
            break;
        case MODEL_MNC_CART:
            col = mnc_cart_collision;
            break;
        case MODEL_MNC_GATE:
            col = mnc_gate_collision;
            break;
        case MODEL_MNC_TRAPEZE:
            col = mnc_trapeze_collision;
            break;
        case MODEL_MNC_TEACUPS:
            col = mnc_teacups_collision;
            break;
        case MODEL_MNC_CUP:
            col = mnc_cup_0_collision;
            break;
    }
    o->collisionData = (void *) col;
}

void mnc_move_to(f32 x, f32 y, f32 z) {
    o->oVelX = x - o->oPosX;
    o->oVelY = y - o->oPosY;
    o->oVelZ = z - o->oPosZ;
    o->oPosX = x;
    o->oPosY = y;
    o->oPosZ = z;
}

void mnc_draw_tilted(s16 pitch, s16 yaw, s16 roll) {
    Vec3f pos;
    Vec3s angle;

    vec3f_set(pos, o->oPosX, o->oPosY, o->oPosZ);
    vec3s_set(angle, pitch, yaw, roll);
    mtxf_rotate_zxy_and_translate(o->transform, pos, angle);
    o->header.gfx.throwMatrix = &o->transform;
}

struct Object *mnc_find(const BehaviorScript *behavior) {
    return cur_obj_nearest_object_with_behavior(behavior);
}

s32 mnc_mario_on(void) {
    return gMarioObject != NULL && gMarioObject->platform == o;
}

/** The camera of a ride. A C button gives it back to the player until he gets off. */
void mnc_ride_camera(Vec3f eye, Vec3f focus, f32 speed) {
    static u32 sLastFrame = 0;
    static s32 sReleased = FALSE;

    if (gGlobalTimer - sLastFrame > 15) {
        sReleased = FALSE;
    }
    sLastFrame = gGlobalTimer;
    if (gPlayer1Controller->buttonPressed & (L_CBUTTONS | R_CBUTTONS | U_CBUTTONS | D_CBUTTONS)) {
        sReleased = TRUE;
    }
    if (!sReleased) {
        hold_camera(eye, focus, speed);
    }
}

// ---- scenery: stands still, solid if its model has collision. BB = model id ----
void bhv_mnc_scenery_init(void) {
    mnc_set_collision(o->oBehParams2ndByte);
}

// ---- confetti ----
void mnc_confetti(struct Object *at, f32 up, s32 count, f32 speed) {
    struct Object *paper;
    s32 i;

    for (i = 0; i < count; i++) {
        paper = spawn_object(at, MODEL_MNC_CONFETTI + i % 3, bhvMncConfetti);
        paper->oPosY += up;
        paper->oMoveAngleYaw = random_u16();
        paper->oFaceAngleYaw = random_u16();
        paper->oFaceAnglePitch = random_u16();
        paper->oAngleVelPitch = 0x600 + (random_u16() & 0x7FF);
        paper->oAngleVelYaw = 0x300 + (random_u16() & 0x3FF);
        paper->oForwardVel = speed * (0.2f + 0.8f * random_float());
        paper->oVelY = speed * (0.4f + 1.1f * random_float());
        obj_scale(paper, 0.7f + 0.7f * random_float());
    }
}

void bhv_mnc_confetti_loop(void) {
    o->oFaceAnglePitch += o->oAngleVelPitch;
    o->oFaceAngleYaw += o->oAngleVelYaw;
    o->oForwardVel *= 0.93f;
    o->oVelY = o->oVelY * 0.93f - 1.1f; // paper: quickly slowed down, then it sinks at 15 a frame
    o->oPosX += o->oForwardVel * sins(o->oMoveAngleYaw) + 1.5f * sins(o->oTimer * 0xA00 + o->oAngleVelYaw * 8);
    o->oPosY += o->oVelY;
    o->oPosZ += o->oForwardVel * coss(o->oMoveAngleYaw);
    if (o->oTimer > 45) {
        obj_scale(o, o->header.gfx.scale[0] * 0.85f);
    }
    if (o->oTimer > 58) {
        obj_mark_for_deletion(o);
    }
}
