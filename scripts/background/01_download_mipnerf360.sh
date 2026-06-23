#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
OUT="$ROOT/data/background"

mkdir -p "$OUT"
cat <<'MSG'
Download the Mip-NeRF 360 garden scene into:
  data/background/garden

Expected layout:
  data/background/garden/images
  data/background/garden/sparse/0   (if already COLMAP processed)

If only raw images are present, official gaussian-splatting convert.py will run COLMAP.
Official dataset page:
  https://jonbarron.info/mipnerf360/
MSG
