#ifndef SLO_OBJECTS_H
#define SLO_OBJECTS_H

#include "types.h"

// Models of Starlight Orrery (ids 0x03-0x16 and 0x35-0x53 belong to the course that is loaded).
#define MODEL_SLO_GEAR_RING       0x03
#define MODEL_SLO_GEAR_STEPS      0x04
#define MODEL_SLO_MOBILE          0x05
#define MODEL_SLO_COMET           0x06
#define MODEL_SLO_STAR_SWITCH     0x07
#define MODEL_SLO_STAR_SWITCH_ON  0x08
#define MODEL_SLO_LIGHT_LINE      0x09
#define MODEL_SLO_METEOR          0x0A
#define MODEL_SLO_CORE_GEAR       0x0B
#define MODEL_SLO_CORE_PISTON     0x0C
#define MODEL_SLO_CORE_PENDULUM   0x0D
#define MODEL_SLO_CORE_WHEEL      0x0E

// A machine at rest: solid, does nothing. The second byte of the parameter picks its collision (table in slo_objects.c).
extern const BehaviorScript bhvSloFixture[];
extern void bhv_slo_fixture_init(void);

#endif
