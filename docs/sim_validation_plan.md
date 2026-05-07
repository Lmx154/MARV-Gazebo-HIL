# Simulation Validation Plan

This document defines validation checkpoints for the MARV Gazebo simulation assets.

## Phase 1: World Launch

Goal:

Verify that the world launches consistently.

Command:

```bash
./scripts/launch_world.sh
```

Pass criteria:

* Gazebo opens
* world name is `marv_field`
* no missing plugin errors
* `/world/marv_field/...` services exist

## Phase 2: Vehicle Startup

Goal:

Verify that the MARV F450 model is present when the world starts.

Command:

```bash
./scripts/launch_world.sh
```

Pass criteria:

* `marv_f450` appears in Gazebo
* no missing mesh errors
* no model path errors
* vehicle does not explode or fall through ground
* NavSat publishes latitude, longitude, altitude, and velocity fields

## Phase 3: Topic Availability

Goal:

Verify that HIL-relevant topics exist.

Command:

```bash
./scripts/list_topics.sh
```

Pass criteria:

* clock topic exists
* pose topic exists
* IMU topic exists
* GPS/NavSat topic exists
* barometer/air pressure topic exists
* magnetometer topic exists or missing status is documented
* actuator/motor command topic exists or missing status is documented

## Phase 4: Physical Parameter Update

Goal:

Update the model using measured F450 values.

Required measurements:

* total mass with battery
* motor-to-center distance
* motor layout
* approximate center of mass
* propulsion information

Pass criteria:

* `docs/f450_physical_params.md` is filled in
* `models/marv_f450/model.sdf` mass is updated
* inertia values are updated or explicitly marked as estimates

## Phase 5: Sensor Rate Check

Goal:

Verify update rates for HIL use.

Pass criteria:

* IMU rate documented
* GPS rate documented
* GPS latitude / longitude verified nonzero when using a nonzero world origin
* barometer rate documented
* magnetometer rate documented
* pose/ground truth rate documented

## Phase 6: External Bridge Readiness

Goal:

Confirm the sim repo is ready for an external bridge.

Pass criteria:

* topic map is filled in
* message types are documented
* world and model launch reproducibly
* no bridge code exists in this repository
