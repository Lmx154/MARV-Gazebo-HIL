#!/usr/bin/env bash
set -e

source "$(dirname "$0")/setup_env.sh"

WORLD="${1:-marv_field}"

gz service -s "/world/${WORLD}/create" \
  --reqtype gz.msgs.EntityFactory \
  --reptype gz.msgs.Boolean \
  --timeout 10000 \
  --req 'sdf_filename: "model://marv_f450", name: "marv_f450", pose: {position: {x: 0, y: 0, z: 0.3}}'
