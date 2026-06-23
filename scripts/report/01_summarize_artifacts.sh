#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
PYTHON="${PYTHON:-/home/gmemory/miniconda3/envs/final/bin/python}"

PYTHONPATH="$ROOT/src" "$PYTHON" -m task1_3dgs.summarize_outputs \
  --root "$ROOT" \
  outputs/object_a/object_a_3dgs.ply \
  outputs/object_b/object_b_3dgs.ply \
  outputs/object_c/object_c_3dgs.ply \
  outputs/background/garden_3dgs.ply \
  outputs/fusion/merged_scene_3dgs.ply \
  outputs/videos/roaming_3dgs.mp4

PYTHONPATH="$ROOT/src" "$PYTHON" -m task1_3dgs.collect_metrics \
  --root "$ROOT" \
  --output outputs/metrics/report_metrics.json

PYTHONPATH="$ROOT/src" "$PYTHON" -m task1_3dgs.export_object_a_curves \
  --root "$ROOT"

PYTHONPATH="$ROOT/src" "$PYTHON" -m task1_3dgs.export_training_curves \
  --root "$ROOT"
