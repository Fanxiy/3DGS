#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
PYTHON="${PYTHON:-/home/gmemory/miniconda3/envs/sopm_py310/bin/python}"
MESH="${1:-$ROOT/outputs/object_b/object_b.obj}"
TEXTURE="${2:-$ROOT/outputs/object_b/object_b_texture.png}"
OUT="${3:-$ROOT/outputs/object_b/object_b_3dgs.ply}"

PYTHONPATH="$ROOT/src" "$PYTHON" -m task1_3dgs.mesh_to_3dgs_ply \
  --mesh "$MESH" \
  --texture "$TEXTURE" \
  --output "$OUT" \
  --num-gaussians 100000 \
  --opacity 0.85
