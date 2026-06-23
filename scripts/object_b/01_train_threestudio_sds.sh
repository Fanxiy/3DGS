#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
TS="$ROOT/external/threestudio"
PROMPT="${1:-a photorealistic wooden treasure chest with gold trim, high detail, 360 degree view}"
PYTHON="${PYTHON:-/home/gmemory/miniconda3/envs/final/bin/python}"
OUT="$ROOT/outputs/object_b"
METRICS="$ROOT/outputs/metrics"
EXP_ROOT="$ROOT/outputs/threestudio_runs"
STEPS="${OBJECT_B_STEPS:-10000}"
WAND_NAME="object_b_threestudio_sds"
SD_MODEL="${SD_MODEL:-/home/gmemory/.cache/huggingface/hub/models--runwayml--stable-diffusion-v1-5/snapshots/451f4fe16113bff5a5d2269ed5ad43b0592e9a14}"

test -d "$TS" || { echo "Missing $TS. Run scripts/setup_external.sh first."; exit 1; }
test -f "$SD_MODEL/model_index.json" || { echo "Missing Stable Diffusion model cache: $SD_MODEL"; exit 1; }
mkdir -p "$OUT" "$METRICS" "$EXP_ROOT"

if [ -e "$OUT/object_b.obj" ] || [ -e "$OUT/object_b_texture.png" ] || [ -e "$OUT/object_b_3dgs.ply" ]; then
  LEGACY="$ROOT/outputs/legacy/object_b_$(date -u +%Y%m%dT%H%M%SZ)"
  mkdir -p "$LEGACY"
  for file in object_b.obj object_b.mtl object_b_texture.png object_b_3dgs.ply; do
    if [ -e "$OUT/$file" ]; then
      mv "$OUT/$file" "$LEGACY/$file"
    fi
  done
  echo "Moved previous Object B outputs to $LEGACY"
fi

cd "$TS"

"$PYTHON" -m pip show threestudio >/dev/null 2>&1 || "$PYTHON" -m pip install -e .

START_TS="$(date +%s)"
WANDB_MODE="${WANDB_MODE:-offline}" "$PYTHON" launch.py \
  --config configs/dreamfusion-sd.yaml \
  --train \
  --gpu 0 \
  exp_root_dir="$EXP_ROOT" \
  tag="$WAND_NAME" \
  system.prompt_processor.prompt="$PROMPT" \
  system.prompt_processor.pretrained_model_name_or_path="$SD_MODEL" \
  system.guidance.pretrained_model_name_or_path="$SD_MODEL" \
  system.loggers.wandb.enable=true \
  system.loggers.wandb.project=HW3_Task1 \
  system.loggers.wandb.name="$WAND_NAME" \
  trainer.max_steps="$STEPS"

RUN_DIR="$(find "$EXP_ROOT/dreamfusion-sd" -path '*/configs/parsed.yaml' -printf '%T@ %h\n' | sort -n | tail -n 1 | sed 's/^[^ ]* //' | xargs dirname)"
CKPT="$RUN_DIR/ckpts/last.ckpt"
test -f "$CKPT" || { echo "Missing checkpoint: $CKPT"; exit 1; }

WANDB_MODE="${WANDB_MODE:-offline}" "$PYTHON" launch.py \
  --config "$RUN_DIR/configs/parsed.yaml" \
  --export \
  --gpu 0 \
  resume="$CKPT" \
  system.exporter_type=mesh-exporter \
  system.exporter.fmt=obj-mtl \
  system.exporter.save_name=object_b \
  system.exporter.context_type=cuda \
  system.exporter.texture_format=png

EXPORT_DIR="$(find "$RUN_DIR/save" -maxdepth 1 -type d -name '*-export' -printf '%T@ %p\n' | sort -n | tail -n 1 | sed 's/^[^ ]* //')"
test -f "$EXPORT_DIR/object_b.obj" || { echo "Missing exported OBJ in $EXPORT_DIR"; exit 1; }
test -f "$EXPORT_DIR/texture_kd.png" || { echo "Missing exported texture in $EXPORT_DIR"; exit 1; }

cp -a "$EXPORT_DIR/object_b.obj" "$OUT/object_b.obj"
cp -a "$EXPORT_DIR/object_b.mtl" "$OUT/object_b.mtl"
cp -a "$EXPORT_DIR/texture_kd.png" "$OUT/object_b_texture.png"
END_TS="$(date +%s)"

PYTHONPATH="$ROOT/src" "$PYTHON" -m task1_3dgs.record_asset_metadata \
  --root "$ROOT" \
  --asset object_b \
  --method "threestudio DreamFusion SDS text-to-3D" \
  --input "$PROMPT" \
  --source "$RUN_DIR" \
  --output "$OUT/object_b.obj" \
  --output "$OUT/object_b_texture.png" \
  --extra training_seconds="$((END_TS - START_TS))" \
  --extra wandb_mode="${WANDB_MODE:-offline}" \
  --extra wandb_run_name="$WAND_NAME" \
  --extra diffusion_prior="$SD_MODEL" \
  --extra train_steps="$STEPS" \
  --note "Fresh text-to-3D optimization in this project; no legacy mesh or fallback asset was reused."

echo "Object B trained and exported:"
echo "  $OUT/object_b.obj"
echo "  $OUT/object_b_texture.png"
