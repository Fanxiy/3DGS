from __future__ import annotations

import argparse
import numpy as np

from .gaussian_ply import GaussianCloud, read_gaussian_ply, write_gaussian_ply


def _vec3(value: str) -> np.ndarray:
    parts = [float(v) for v in value.split(",")]
    if len(parts) != 3:
        raise argparse.ArgumentTypeError("Expected comma-separated x,y,z")
    return np.asarray(parts, dtype=np.float32)


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Crop a 3DGS PLY by bbox and opacity.")
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--bbox-min", type=_vec3, required=True)
    parser.add_argument("--bbox-max", type=_vec3, required=True)
    parser.add_argument("--min-opacity", type=float, default=0.0)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    cloud = read_gaussian_ply(args.input)
    xyz = cloud.xyz
    mask = np.all((xyz >= args.bbox_min[None, :]) & (xyz <= args.bbox_max[None, :]), axis=1)
    if "opacity" in cloud.fields:
        mask &= cloud.data["opacity"] >= args.min_opacity
    cropped = GaussianCloud(cloud.data[mask].copy())
    write_gaussian_ply(args.output, cropped)
    print(f"Cropped {cloud.count} -> {cropped.count} splats")


if __name__ == "__main__":
    main()
