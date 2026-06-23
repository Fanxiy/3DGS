#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
PYTHON="${PYTHON:-/home/gmemory/miniconda3/envs/sopm_py310/bin/python}"
IN="${1:-$ROOT/outputs/object_a/object_a_3dgs_full.ply}"
OUT="${2:-$ROOT/outputs/object_a/object_a_3dgs.ply}"
BBOX_MIN="${3:--1,-1,-1}"
BBOX_MAX="${4:-1,1,1}"

PYTHONPATH="$ROOT/src" "$PYTHON" -m task1_3dgs.crop_gaussian_ply \
  --input "$IN" \
  --output "$OUT" \
  --bbox-min="$BBOX_MIN" \
  --bbox-max="$BBOX_MAX" \
  --min-opacity 0.02

echo "Cropped Object A PLY: $OUT"
