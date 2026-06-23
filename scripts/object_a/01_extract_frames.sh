#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
VIDEO="${1:?Usage: $0 /path/to/object_video.mp4 [fps]}"
FPS="${2:-2}"
OUT="$ROOT/data/object_a/images"

mkdir -p "$OUT"
ffmpeg -y -i "$VIDEO" -vf "fps=${FPS},scale='min(1600,iw)':-2" "$OUT/frame_%05d.jpg"
echo "Frames written to $OUT"
