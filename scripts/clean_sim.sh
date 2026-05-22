#!/usr/bin/env bash
set -e

echo "Killing Gazebo Sim processes owned by current user..."

pkill -u "$USER" -f "gazebo.gz sim|gz sim" || true
pkill -u "$USER" -f "gazebo.gz gzserver|gzserver" || true
pkill -u "$USER" -f "gazebo.gz gui|gz gui" || true

echo "Done."
