#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
GS="$ROOT/external/gaussian-splatting"
SCENE="$ROOT/data/background/garden"
OUT="$ROOT/outputs/background/garden_3dgs"
PYTHON="${PYTHON:-python}"
export QT_QPA_PLATFORM="${QT_QPA_PLATFORM:-offscreen}"

test -d "$GS" || { echo "Missing $GS. Run scripts/setup_external.sh first."; exit 1; }
test -d "$SCENE" || { echo "Missing scene directory: $SCENE"; exit 1; }
mkdir -p "$OUT"

if [ ! -d "$SCENE/sparse/0" ]; then
  if [ -d "$SCENE/images" ] && [ ! -d "$SCENE/input" ]; then
    mkdir -p "$SCENE/input"
    find "$SCENE/images" -maxdepth 1 -type f \( -iname '*.jpg' -o -iname '*.jpeg' -o -iname '*.png' \) -exec cp -a {} "$SCENE/input/" \;
  fi
  "$PYTHON" "$GS/convert.py" -s "$SCENE" --no_gpu --magick_executable mogrify --resize
fi

"$PYTHON" "$GS/train.py" \
  -s "$SCENE" \
  -m "$OUT" \
  --eval \
  --iterations 30000

"$PYTHON" "$GS/render.py" -m "$OUT" --iteration 30000
"$PYTHON" "$GS/metrics.py" -m "$OUT"

cp "$OUT/point_cloud/iteration_30000/point_cloud.ply" "$ROOT/outputs/background/garden_3dgs.ply"
echo "Background 3DGS PLY: outputs/background/garden_3dgs.ply"
