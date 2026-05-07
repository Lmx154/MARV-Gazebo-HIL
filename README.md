# MARV Gazebo Sim

This repository contains the Gazebo simulation assets for MARV HIL development.

It owns:

- Gazebo worlds
- vehicle models
- terrain and environment files
- simulation launch scripts
- Gazebo topic documentation
- physical vehicle parameter documentation

It does not own:

- Gazebo Transport bridge code
- Cerberus backend code
- HiLink protocol code
- MARV flight controller firmware

The purpose of this repository is to provide a stable, reproducible Gazebo simulation environment that external HIL tooling can connect to.

## Launch

The default world includes the MARV F450 model at startup so Gazebo NavSat has a geographic origin and publishes latitude / longitude.

```bash
./scripts/launch_world.sh
```

In another terminal, inspect the bridge-facing topics:

```bash
./scripts/list_topics.sh
```

Use `scripts/spawn_f450.sh` only for alternate worlds that do not already include `marv_f450`.
