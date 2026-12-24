// Functions of the behaviors of course 16. The scripts are in behaviors.c, models and paths in expansion/levels/tbt/machines.py.
#include <libultraship.h>
#include "sm64.h"
#include "types.h"
#include "behavior_data.h"
#include "object_constants.h"
#include "object_fields.h"
#include "engine/math_util.h"
#include "engine/surface_load.h"
#include "game/object_helpers.h"
#include "game/object_list_processor.h"
#include "objects.h"

#define o gCurrentObject

// BB: 0 engine, 1-3 wagons
void bhv_tbt_train_init(void) {
    static const Collision *const sCollision[] = { tbt_engine_collision, tbt_wagon_a_collision, tbt_wagon_b_collision,
                                                   tbt_caboose_collision };
    o->collisionData = (Collision *) sCollision[o->oBehParams2ndByte & 3];
}

// BB: place in the chain, 0 is the smallest
void bhv_tbt_domino_init(void) {
    o->collisionData = (Collision *) tbt_domino_a_collision;
    cur_obj_scale(tbt_domino_chain[o->oBehParams2ndByte][3] / 1000.0f);
}

// BB: note, 0 is the low C; DD: 1 for black keys
void bhv_tbt_piano_key_init(void) {
    o->collisionData = (Collision *) ((o->oBehParams & 0xFF) ? tbt_key_black_collision : tbt_key_white_collision);
}
