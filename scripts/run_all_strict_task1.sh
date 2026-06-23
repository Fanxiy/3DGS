#!/usr/bin/env bash
set -euo pipefail

cat <<'MSG'
Strict HW3 Task 1 execution order:

0. Environment and external code
   conda env create -f environment.yml
   conda activate hw3_task1_3dgs
   bash scripts/setup_external.sh

1. Object A: phone multi-view reconstruction
   Put images in data/object_a/images, or:
   bash scripts/object_a/01_extract_frames.sh /path/to/object_video.mp4 2
   bash scripts/object_a/02_colmap_and_convert.sh
   bash scripts/object_a/03_train_3dgs.sh
   bash scripts/object_a/04_crop_object.sh outputs/object_a/object_a_3dgs_full.ply outputs/object_a/object_a_3dgs.ply "xmin,ymin,zmin" "xmax,ymax,zmax"

2. Object B: text-to-3D with threestudio SDS
   bash scripts/object_b/01_train_threestudio_sds.sh "your prompt"
   Export mesh to outputs/object_b/object_b.obj and outputs/object_b/object_b_texture.png
   bash scripts/object_b/02_mesh_to_3dgs.sh

3. Object C: Zero123 single-image-to-3D
   bash scripts/object_c/01_preprocess_image.sh /path/to/object_c_photo.jpg
   bash scripts/object_c/02_train_zero123.sh
   Export mesh to outputs/object_c/object_c.obj and outputs/object_c/object_c_texture.png
   bash scripts/object_c/03_mesh_to_3dgs.sh

4. Background: Mip-NeRF 360 scene with official 3DGS
   Put garden scene in data/background/garden
   bash scripts/background/02_prepare_and_train_3dgs.sh

5. Fusion and rendering
   Edit configs/fusion.yaml
   bash scripts/fusion/01_merge_scene.sh
   bash scripts/fusion/02_render_video.sh
   bash scripts/report/01_summarize_artifacts.sh

6. Report
   Fill report/main.tex and compile with latexmk/xelatex.
MSG
