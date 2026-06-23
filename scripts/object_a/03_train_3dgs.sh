#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
GS="$ROOT/external/gaussian-splatting"
SCENE="$ROOT/data/object_a"
OUT="$ROOT/outputs/object_a/gaussian_model"
PYTHON="${PYTHON:-/home/gmemory/miniconda3/envs/sopm_py310/bin/python}"
WANDB_NAME="${WANDB_NAME:-object_a_official_3dgs}"
TEST_ITERS="${TEST_ITERS:-7000 30000}"
SAVE_ITERS="${SAVE_ITERS:-7000 30000}"

test -d "$GS" || { echo "Missing $GS. Run scripts/setup_external.sh first."; exit 1; }
test -d "$SCENE/sparse/0" || { echo "Missing COLMAP sparse model. Run scripts/object_a/02_colmap_and_convert.sh first."; exit 1; }
mkdir -p "$OUT"

GS_ENABLE_WANDB=1 GS_WANDB_PROJECT=HW3_Task1 GS_WANDB_NAME="$WANDB_NAME" GS_TEST_ITERATIONS="$TEST_ITERS" WANDB_MODE="${WANDB_MODE:-offline}" "$PYTHON" "$GS/train.py" \
  -s "$SCENE" \
  -m "$OUT" \
  --eval \
  --disable_viewer \
  --iterations 30000 \
  --test_iterations $TEST_ITERS \
  --save_iterations $SAVE_ITERS

"$PYTHON" "$GS/render.py" -m "$OUT" --iteration 30000
"$PYTHON" "$GS/metrics.py" -m "$OUT"

cp "$OUT/point_cloud/iteration_30000/point_cloud.ply" "$ROOT/outputs/object_a/object_a_3dgs_full.ply"
echo "Full Object A 3DGS PLY: outputs/object_a/object_a_3dgs_full.ply"
