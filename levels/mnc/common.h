// Includes for the C files of Midnight Carnival's objects (not for behaviors.c).
#pragma once
#include <libultraship.h>
#include "sm64.h"
#include "types.h"
#include "behavior_data.h"
#include "model_ids.h"
#include "seq_ids.h"
#include "dialog_ids.h"
#include "sounds.h"
#include "object_constants.h"
#include "object_fields.h"
#include "surface_terrains.h"
#include "audio/external.h"
#include "engine/math_util.h"
#include "engine/surface_collision.h"
#include "engine/surface_load.h"
#include "engine/behavior_script.h"
#include "game/area.h"
#include "game/behavior_actions.h"
#include "game/camera.h"
#include "game/game_init.h"
#include "game/ingame_menu.h"
#include "game/interaction.h"
#include "game/level_update.h"
#include "game/mario.h"
#include "game/mario_actions_cutscene.h"
#include "game/object_helpers.h"
#include "game/object_list_processor.h"
#include "game/spawn_sound.h"
#include "cc_objects.h"
#include "levels/mnc/mnc_assets.h"
#include "levels/mnc/objects.h"

#define o gCurrentObject

// free per-object variables; every behavior gives them its own names
#define oMncF0 OBJECT_FIELD_F32(0x1B)
#define oMncF1 OBJECT_FIELD_F32(0x1C)
#define oMncF2 OBJECT_FIELD_F32(0x1D)
#define oMncF3 OBJECT_FIELD_F32(0x1E)
#define oMncS0 OBJECT_FIELD_S32(0x1F)
#define oMncS1 OBJECT_FIELD_S32(0x20)
#define oMncS2 OBJECT_FIELD_S32(0x21)
#define oMncS3 OBJECT_FIELD_S32(0x22)

#define DEG(d) ((s16) ((d) * 65536.0f / 360.0f))
