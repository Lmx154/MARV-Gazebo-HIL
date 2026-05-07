#!/usr/bin/env bash
set -e

echo "Killing Gazebo Sim processes owned by current user..."

pkill -u "$USER" -f "gz sim" || true
pkill -u "$USER" -f "gzserver" || true
pkill -u "$USER" -f "gz gui" || true

echo "Done."
