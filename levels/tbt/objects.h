#pragma once
#include "types.h"
#include "tbt_models.h"

// Behavior scripts are in behaviors.c, functions in objects.c. For now everything stands still.
extern const BehaviorScript bhvTbtTrain[];
extern const BehaviorScript bhvTbtDomino[];
extern const BehaviorScript bhvTbtJackBox[];
extern const BehaviorScript bhvTbtJackLid[];
extern const BehaviorScript bhvTbtJackCrank[];
extern const BehaviorScript bhvTbtTop[];
extern const BehaviorScript bhvTbtPianoKey[];
extern const BehaviorScript bhvTbtChestLid[];
extern const BehaviorScript bhvTbtMobile[];
extern const BehaviorScript bhvTbtMarble[];
extern const BehaviorScript bhvTbtDoll[];
extern const BehaviorScript bhvTbtDollHead[];
extern const BehaviorScript bhvTbtFirePanel[];

void bhv_tbt_train_init(void);
void bhv_tbt_domino_init(void);
void bhv_tbt_piano_key_init(void);
