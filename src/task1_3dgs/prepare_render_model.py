from __future__ import annotations

import argparse
import shutil
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create an official gaussian-splatting model directory whose point cloud is the merged scene."
    )
    parser.add_argument("--background-model", required=True, help="Trained background model directory.")
    parser.add_argument("--merged-ply", required=True, help="Merged 3DGS PLY path.")
    parser.add_argument("--output-model", required=True, help="Output model directory for render.py/SIBR.")
    parser.add_argument("--iteration", type=int, default=30000)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    bg = Path(args.background_model)
    merged = Path(args.merged_ply)
    out = Path(args.output_model)
    if not bg.exists():
        raise FileNotFoundError(bg)
    if not merged.exists():
        raise FileNotFoundError(merged)
    out.mkdir(parents=True, exist_ok=True)
    for name in ("cfg_args", "cameras.json", "input.ply"):
        src = bg / name
        if src.exists():
            shutil.copy2(src, out / name)
    pc_dir = out / "point_cloud" / f"iteration_{args.iteration}"
    pc_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(merged, pc_dir / "point_cloud.ply")
    print(f"Prepared renderable model directory: {out}")


if __name__ == "__main__":
    main()
