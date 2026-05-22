#!/usr/bin/env bash
set -e

source "$(dirname "$0")/setup_env.sh"

echo "=== Gazebo topics ==="
gazebo.gz topic -l

echo
echo "=== Likely HIL-relevant topics ==="
gazebo.gz topic -l | grep -Ei 'clock|pose|imu|navsat|gps|mag|pressure|baro|joint|motor|cmd|velocity|odometry' || true

echo
echo "=== World services ==="
gazebo.gz service -l | grep -Ei 'world|create|entity|set_pose|remove' || true
