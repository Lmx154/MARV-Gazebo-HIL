# Sensor Requirements

This document defines the Gazebo sensor data required by the external HIL bridge.

The sim repository only needs to expose these through Gazebo Transport topics. It does not convert them to HiLink.

## Required Simulation Data

### Clock

Required for deterministic HIL timing.

Expected data:

- simulation time
- paused/running state if available
- step timing

### IMU

Required for estimator validation.

Expected data:

- linear acceleration
- angular velocity
- orientation if available
- timestamp

### GPS / NavSat

Required for global navigation validation.

Expected data:

- latitude
- longitude
- altitude
- velocity if available
- fix status if available

### Barometer / Air Pressure

Required for altitude estimation.

Expected data:

- pressure
- temperature if available
- altitude if available

### Magnetometer

Required for heading estimation.

Expected data:

- magnetic field vector
- timestamp

### Pose / Ground Truth

Required for validation only.

Expected data:

- world position
- world orientation
- linear velocity
- angular velocity if available

### Actuator Interface

Required for closed-loop HIL.

Expected capability:

- accept motor command inputs from external bridge
- update vehicle dynamics based on motor commands

## Topic Mapping

The actual topic names are recorded in:

`docs/gazebo_topic_map.md`
