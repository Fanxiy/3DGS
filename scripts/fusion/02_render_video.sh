#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
PYTHON="${PYTHON:-/home/gmemory/miniconda3/envs/sopm_py310/bin/python}"

PYTHONPATH="$ROOT/src" "$PYTHON" -m task1_3dgs.render_roaming_video \
  --root "$ROOT" \
  --config configs/fusion.yaml \
  --iteration 30000
