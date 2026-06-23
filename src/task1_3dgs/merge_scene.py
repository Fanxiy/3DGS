from __future__ import annotations

import argparse
import json
from pathlib import Path

from .config import load_yaml, project_path
from .gaussian_ply import concatenate_clouds, filter_cloud, read_gaussian_ply, write_gaussian_ply
from .transforms import transform_cloud


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Merge background and foreground 3DGS PLY files.")
    parser.add_argument("--config", default="configs/fusion.yaml")
    parser.add_argument("--root", default=".")
    parser.add_argument("--output", default=None)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    root = Path(args.root).resolve()
    cfg = load_yaml(project_path(root, args.config))
    min_opacity = float(cfg.get("filter", {}).get("min_opacity", 0.0))
    max_scale = cfg.get("filter", {}).get("max_scale")
    max_scale = None if max_scale is None else float(max_scale)

    clouds = []
    summary = {}
    background = filter_cloud(
        read_gaussian_ply(project_path(root, cfg["inputs"]["background"])),
        min_opacity=min_opacity,
        max_scale=max_scale,
    )
    clouds.append(background)
    summary["background"] = background.count

    object_cfg = cfg.get("objects", {})
    for name in ("object_a", "object_b", "object_c"):
        in_path = project_path(root, cfg["inputs"][name])
        cloud = filter_cloud(read_gaussian_ply(in_path), min_opacity=min_opacity, max_scale=max_scale)
        tcfg = object_cfg.get(name, {})
        cloud = transform_cloud(
            cloud,
            translation=tcfg.get("translation", [0, 0, 0]),
            rotation_deg=tcfg.get("rotation_deg", [0, 0, 0]),
            scale=float(tcfg.get("scale", 1.0)),
            anchor=tcfg.get("anchor", "bottom_center"),
        )
        clouds.append(cloud)
        summary[name] = cloud.count

    merged = concatenate_clouds(clouds)
    out_path = project_path(root, args.output or cfg["output"]["merged_ply"])
    write_gaussian_ply(out_path, merged)
    summary["merged"] = merged.count
    metrics_path = project_path(root, cfg["output"].get("metrics", "outputs/metrics/fusion_summary.json"))
    metrics_path.parent.mkdir(parents=True, exist_ok=True)
    metrics_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    print(f"Wrote merged scene: {out_path}")


if __name__ == "__main__":
    main()
