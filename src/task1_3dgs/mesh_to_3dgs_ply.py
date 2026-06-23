from __future__ import annotations

import argparse
from pathlib import Path

from .gaussian_ply import create_3dgs_records, write_gaussian_ply
from .mesh_sampling import sample_mesh_surface


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Convert a textured mesh to official 3DGS-style PLY splats.")
    parser.add_argument("--mesh", required=True, help="Input OBJ/PLY mesh path.")
    parser.add_argument("--texture", default=None, help="Optional texture image path.")
    parser.add_argument("--output", required=True, help="Output 3DGS PLY path.")
    parser.add_argument("--num-gaussians", type=int, default=100000)
    parser.add_argument("--opacity", type=float, default=0.85)
    parser.add_argument("--scale-multiplier", type=float, default=1.0)
    parser.add_argument("--seed", type=int, default=42)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    xyz, rgb, normals, local_scale = sample_mesh_surface(
        mesh_path=args.mesh,
        texture_path=args.texture,
        count=args.num_gaussians,
        seed=args.seed,
    )
    cloud = create_3dgs_records(
        xyz=xyz,
        rgb=rgb,
        opacity=args.opacity,
        scale=local_scale * args.scale_multiplier,
        normals=normals,
    )
    write_gaussian_ply(Path(args.output), cloud)
    print(f"Wrote {cloud.count} Gaussian splats to {args.output}")


if __name__ == "__main__":
    main()
