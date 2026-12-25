#pragma once
#include "types.h"
#include "tbt_models.h"

// Behaviors of course 16. Scripts: behaviors.c; functions: machines.c and foes.c; places: expansion/levels/tbt/*.py
#define TBT_BEHAVIOR(script, function)     \
    extern const BehaviorScript script[]; \
    void function(void);

TBT_BEHAVIOR(bhvTbtTrain, bhv_tbt_train_loop)
TBT_BEHAVIOR(bhvTbtPuff, bhv_tbt_puff_loop)
extern const BehaviorScript bhvTbtCotton[];
TBT_BEHAVIOR(bhvTbtYoyo, bhv_tbt_yoyo_loop)
TBT_BEHAVIOR(bhvTbtDomino, bhv_tbt_domino_loop)
TBT_BEHAVIOR(bhvTbtChestLid, bhv_tbt_chest_lid_loop)
TBT_BEHAVIOR(bhvTbtJackBox, bhv_tbt_jack_box_loop)
TBT_BEHAVIOR(bhvTbtJackLid, bhv_tbt_jack_lid_loop)
TBT_BEHAVIOR(bhvTbtJackCrank, bhv_tbt_jack_crank_loop)
TBT_BEHAVIOR(bhvTbtJackClown, bhv_tbt_jack_clown_loop)
TBT_BEHAVIOR(bhvTbtMobile, bhv_tbt_mobile_loop)
TBT_BEHAVIOR(bhvTbtTop, bhv_tbt_top_loop)
TBT_BEHAVIOR(bhvTbtCannonRest, bhv_tbt_cannon_rest_loop)
TBT_BEHAVIOR(bhvTbtPianoKey, bhv_tbt_piano_key_loop)
TBT_BEHAVIOR(bhvTbtMarble, bhv_tbt_marble_loop)
TBT_BEHAVIOR(bhvTbtDoll, bhv_tbt_doll_loop)
TBT_BEHAVIOR(bhvTbtDollHead, bhv_tbt_doll_head_loop)
TBT_BEHAVIOR(bhvTbtFire, bhv_tbt_fire_loop)
TBT_BEHAVIOR(bhvTbtFirePanel, bhv_tbt_fire_panel_loop)
TBT_BEHAVIOR(bhvTbtDustBunny, bhv_tbt_dust_bunny_loop)
TBT_BEHAVIOR(bhvTbtSoldier, bhv_tbt_soldier_loop)
TBT_BEHAVIOR(bhvTbtWindupKey, bhv_tbt_windup_key_loop)
TBT_BEHAVIOR(bhvTbtFish, bhv_tbt_fish_loop)
TBT_BEHAVIOR(bhvTbtGlass, bhv_tbt_glass_loop)
TBT_BEHAVIOR(bhvTbtChimney, bhv_tbt_chimney_loop)
TBT_BEHAVIOR(bhvTbtRocker, bhv_tbt_rocker_loop)
TBT_BEHAVIOR(bhvTbtPortraitEyes, bhv_tbt_portrait_eyes_loop)
TBT_BEHAVIOR(bhvTbtArrival, bhv_tbt_arrival_loop)
TBT_BEHAVIOR(bhvTbtTeddyHead, bhv_tbt_teddy_head_loop)
TBT_BEHAVIOR(bhvTbtPlane, bhv_tbt_plane_loop)
TBT_BEHAVIOR(bhvTbtAirStone, bhv_tbt_air_stone_loop)
TBT_BEHAVIOR(bhvTbtBubble, bhv_tbt_bubble_loop)
extern const BehaviorScript bhvTbtChair[];
