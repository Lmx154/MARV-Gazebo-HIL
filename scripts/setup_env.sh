#!/usr/bin/env bash
set -e

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

export MARV_GZ_SIM_ROOT="$REPO_ROOT"

export GZ_SIM_RESOURCE_PATH="$REPO_ROOT/models:$REPO_ROOT/worlds:$REPO_ROOT/third_party/PX4-gazebo-models/models:$REPO_ROOT/third_party/PX4-gazebo-models/worlds:${GZ_SIM_RESOURCE_PATH:-}"

echo "MARV_GZ_SIM_ROOT=$MARV_GZ_SIM_ROOT"
echo "GZ_SIM_RESOURCE_PATH=$GZ_SIM_RESOURCE_PATH"
