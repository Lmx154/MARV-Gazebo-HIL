#!/usr/bin/env bash
set -e

source "$(dirname "$0")/setup_env.sh"

WORLD="${1:-marv_field}"

if [[ "$WORLD" == "marv_field" && "${2:-}" != "--force" ]]; then
  echo "worlds/marv_field.sdf already includes marv_f450 at startup."
  echo "Use this script only for alternate worlds, or pass --force to call the create service anyway."
  exit 0
fi

gazebo.gz service -s "/world/${WORLD}/create" \
  --reqtype gz.msgs.EntityFactory \
  --reptype gz.msgs.Boolean \
  --timeout 10000 \
  --req 'sdf_filename: "model://marv_f450", name: "marv_f450", pose: {position: {x: 0, y: 0, z: 0.3}}'
