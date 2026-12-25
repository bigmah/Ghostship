#ifndef CC_OBJECTS_H
#define CC_OBJECTS_H

#include "types.h"

// custom behaviors
extern const BehaviorScript bhvCcMovingPlatform[];
extern const BehaviorScript bhvCcCollectGoal[];
extern const BehaviorScript bhvCcCollectItem[];
extern const BehaviorScript bhvCcStarMarker[];
extern const BehaviorScript bhvCcGravityZone[];

// native loop functions used by the behavior scripts
extern void bhv_cc_moving_platform_loop(void);
extern void bhv_cc_collect_item_loop(void);
extern void bhv_cc_collect_goal_loop(void);
extern void bhv_cc_gravity_zone_loop(void);
extern void cc_star_marker_override(f32 *x, f32 *y, f32 *z);

// custom models (GeoLayout) + collision, normally emitted by the exporter
extern const GeoLayout cc_platform_geo[];
extern const Collision cc_platform_collision[];

#endif
