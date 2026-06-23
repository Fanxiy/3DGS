#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
GS="$ROOT/external/gaussian-splatting"
SCENE="$ROOT/data/object_a"
PYTHON="${PYTHON:-python}"
export QT_QPA_PLATFORM="${QT_QPA_PLATFORM:-offscreen}"

test -d "$GS" || { echo "Missing $GS. Run scripts/setup_external.sh first."; exit 1; }
test -d "$SCENE/images" || { echo "Missing object images: $SCENE/images"; exit 1; }

mkdir -p "$SCENE/input"
find "$SCENE/input" -maxdepth 1 -type f -delete
find "$SCENE/images" -maxdepth 1 -type f \( -iname '*.jpg' -o -iname '*.jpeg' -o -iname '*.png' \) -exec cp -a {} "$SCENE/input/" \;

COUNT="$(find "$SCENE/input" -maxdepth 1 -type f | wc -l)"
if [ "$COUNT" -lt 20 ]; then
  echo "Too few input images for COLMAP: $COUNT. Check $SCENE/images"
  exit 1
fi

"$PYTHON" "$GS/convert.py" \
  -s "$SCENE" \
  --no_gpu \
  --magick_executable mogrify \
  --resize

echo "COLMAP sparse model and resized images prepared under $SCENE"
