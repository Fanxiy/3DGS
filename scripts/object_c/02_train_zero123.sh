#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
TS="$ROOT/external/threestudio"
INPUT="$ROOT/data/object_c/processed/input_rgba.png"
PYTHON="${PYTHON:-/home/gmemory/miniconda3/envs/final/bin/python}"
OUT="$ROOT/outputs/object_c"
METRICS="$ROOT/outputs/metrics"
EXP_ROOT="$ROOT/outputs/threestudio_runs"
CKPT_ZERO123="$TS/load/zero123/zero123-xl.ckpt"
EXPECTED_CKPT_BYTES=15000000000
STEPS="${OBJECT_C_STEPS:-600}"
WAND_NAME="object_c_zero123_single_image"

test -f "$INPUT" || { echo "Missing preprocessed image: $INPUT"; exit 1; }
test -d "$TS" || { echo "Missing $TS. Run scripts/setup_external.sh first."; exit 1; }
test -f "$CKPT_ZERO123" || { echo "Missing Zero123 checkpoint: $CKPT_ZERO123"; exit 1; }
ACTUAL_CKPT_BYTES="$(stat -c '%s' "$CKPT_ZERO123")"
if [ "$ACTUAL_CKPT_BYTES" -lt "$EXPECTED_CKPT_BYTES" ]; then
  echo "Zero123 checkpoint is incomplete: $ACTUAL_CKPT_BYTES bytes. Resume download first."
  exit 1
fi

mkdir -p "$OUT" "$METRICS" "$EXP_ROOT"

if [ -e "$OUT/object_c.obj" ] || [ -e "$OUT/object_c_texture.png" ] || [ -e "$OUT/object_c_3dgs.ply" ]; then
  LEGACY="$ROOT/outputs/legacy/object_c_$(date -u +%Y%m%dT%H%M%SZ)"
  mkdir -p "$LEGACY"
  for file in object_c.obj object_c.mtl object_c_texture.png object_c_3dgs.ply; do
    if [ -e "$OUT/$file" ]; then
      mv "$OUT/$file" "$LEGACY/$file"
    fi
  done
  echo "Moved previous Object C outputs to $LEGACY"
fi

cd "$TS"

"$PYTHON" -m pip show threestudio >/dev/null 2>&1 || "$PYTHON" -m pip install -e .

START_TS="$(date +%s)"
WANDB_MODE="${WANDB_MODE:-offline}" "$PYTHON" launch.py \
  --config configs/zero123.yaml \
  --train \
  --gpu 0 \
  exp_root_dir="$EXP_ROOT" \
  tag="$WAND_NAME" \
  data.image_path="$INPUT" \
  system.loggers.wandb.enable=true \
  system.loggers.wandb.project=HW3_Task1 \
  system.loggers.wandb.name="$WAND_NAME" \
  trainer.max_steps="$STEPS"

RUN_DIR="$(find "$EXP_ROOT/zero123" -path '*/configs/parsed.yaml' -printf '%T@ %h\n' | sort -n | tail -n 1 | sed 's/^[^ ]* //' | xargs dirname)"
CKPT="$RUN_DIR/ckpts/last.ckpt"
test -f "$CKPT" || { echo "Missing checkpoint: $CKPT"; exit 1; }

WANDB_MODE="${WANDB_MODE:-offline}" "$PYTHON" launch.py \
  --config "$RUN_DIR/configs/parsed.yaml" \
  --export \
  --gpu 0 \
  resume="$CKPT" \
  system.exporter_type=mesh-exporter \
  system.exporter.fmt=obj-mtl \
  system.exporter.save_name=object_c \
  system.exporter.context_type=cuda \
  system.exporter.texture_format=png

EXPORT_DIR="$(find "$RUN_DIR/save" -maxdepth 1 -type d -name '*-export' -printf '%T@ %p\n' | sort -n | tail -n 1 | sed 's/^[^ ]* //')"
test -f "$EXPORT_DIR/object_c.obj" || { echo "Missing exported OBJ in $EXPORT_DIR"; exit 1; }
test -f "$EXPORT_DIR/texture_kd.png" || { echo "Missing exported texture in $EXPORT_DIR"; exit 1; }

cp -a "$EXPORT_DIR/object_c.obj" "$OUT/object_c.obj"
cp -a "$EXPORT_DIR/object_c.mtl" "$OUT/object_c.mtl"
cp -a "$EXPORT_DIR/texture_kd.png" "$OUT/object_c_texture.png"
END_TS="$(date +%s)"

PYTHONPATH="$ROOT/src" "$PYTHON" -m task1_3dgs.record_asset_metadata \
  --root "$ROOT" \
  --asset object_c \
  --method "threestudio Zero123 single-image-to-3D" \
  --input "$INPUT" \
  --source "$RUN_DIR" \
  --output "$OUT/object_c.obj" \
  --output "$OUT/object_c_texture.png" \
  --extra training_seconds="$((END_TS - START_TS))" \
  --extra wandb_mode="${WANDB_MODE:-offline}" \
  --extra wandb_run_name="$WAND_NAME" \
  --extra train_steps="$STEPS" \
  --note "Fresh Zero123 single-image optimization in this project from the user-provided photo; no legacy mesh or fallback asset was reused."

echo "Object C trained and exported:"
echo "  $OUT/object_c.obj"
echo "  $OUT/object_c_texture.png"
