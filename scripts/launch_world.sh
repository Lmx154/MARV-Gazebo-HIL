#!/usr/bin/env bash
set -e

source "$(dirname "$0")/setup_env.sh"

WORLD="${1:-marv_field}"

gazebo.gz sim "$MARV_GZ_SIM_ROOT/worlds/${WORLD}.sdf"
