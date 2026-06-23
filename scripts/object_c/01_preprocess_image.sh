#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
PYTHON="${PYTHON:-/home/gmemory/miniconda3/envs/sopm_py310/bin/python}"
IN="${1:?Usage: $0 /path/to/single_object_image.jpg}"
OUT="$ROOT/data/object_c/processed/input_rgba.png"

PYTHONPATH="$ROOT/src" "$PYTHON" -m task1_3dgs.preprocess_single_image \
  --input "$IN" \
  --output "$OUT" \
  --size 256 \
  --remove-background

echo "Zero123-ready RGBA image: $OUT"
