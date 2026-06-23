#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

mkdir -p external

if [ ! -d external/gaussian-splatting ]; then
  git clone --recursive https://github.com/graphdeco-inria/gaussian-splatting.git external/gaussian-splatting
fi

if [ ! -d external/threestudio ]; then
  git clone https://github.com/threestudio-project/threestudio.git external/threestudio
fi

if [ ! -d external/zero123 ]; then
  cat <<'MSG'
Zero123 has multiple community training/export forks. Install the Zero123 fork required by your course/instructor into:
  external/zero123

Recommended strict route:
  1. Use a Zero123 or Zero123++ implementation that can optimize/export a textured mesh from one image.
  2. Export:
       outputs/object_c/object_c.obj
       outputs/object_c/object_c_texture.png
  3. Run scripts/object_c/03_mesh_to_3dgs.sh
MSG
fi

echo "External repository bootstrap complete."
