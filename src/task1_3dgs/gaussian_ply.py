from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable

import numpy as np
from plyfile import PlyData, PlyElement


REQUIRED_POSITION_FIELDS = ("x", "y", "z")


@dataclass
class GaussianCloud:
    """A light-weight container for 3DGS-compatible PLY vertex records."""

    data: np.ndarray

    @property
    def count(self) -> int:
        return int(self.data.shape[0])

    @property
    def fields(self) -> tuple[str, ...]:
        return tuple(self.data.dtype.names or ())

    @property
    def xyz(self) -> np.ndarray:
        return np.stack([self.data["x"], self.data["y"], self.data["z"]], axis=1)

    def copy(self) -> "GaussianCloud":
        return GaussianCloud(self.data.copy())


def read_gaussian_ply(path: str | Path) -> GaussianCloud:
    path = Path(path)
    ply = PlyData.read(path)
    if "vertex" not in ply:
        raise ValueError(f"{path} does not contain a vertex element")
    data = ply["vertex"].data
    names = set(data.dtype.names or ())
    missing = [name for name in REQUIRED_POSITION_FIELDS if name not in names]
    if missing:
        raise ValueError(f"{path} is missing required fields: {missing}")
    return GaussianCloud(data.copy())


def write_gaussian_ply(path: str | Path, cloud: GaussianCloud) -> None:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    element = PlyElement.describe(cloud.data, "vertex")
    PlyData([element], text=False).write(path)


def concatenate_clouds(clouds: Iterable[GaussianCloud]) -> GaussianCloud:
    clouds = list(clouds)
    if not clouds:
        raise ValueError("No clouds were provided")
    dtype = clouds[0].data.dtype
    for cloud in clouds:
        if cloud.data.dtype != dtype:
            raise ValueError(
                "All Gaussian PLY files must share the same dtype/fields before "
                "concatenation. Convert generated assets with mesh_to_3dgs_ply.py."
            )
    return GaussianCloud(np.concatenate([cloud.data for cloud in clouds], axis=0))


def default_3dgs_dtype(sh_degree: int = 3) -> np.dtype:
    if sh_degree != 3:
        raise ValueError("This project emits the standard official 3DGS SH degree 3 layout")
    names: list[tuple[str, str]] = [
        ("x", "f4"),
        ("y", "f4"),
        ("z", "f4"),
        ("nx", "f4"),
        ("ny", "f4"),
        ("nz", "f4"),
        ("f_dc_0", "f4"),
        ("f_dc_1", "f4"),
        ("f_dc_2", "f4"),
    ]
    names.extend((f"f_rest_{i}", "f4") for i in range(45))
    names.extend(
        [
            ("opacity", "f4"),
            ("scale_0", "f4"),
            ("scale_1", "f4"),
            ("scale_2", "f4"),
            ("rot_0", "f4"),
            ("rot_1", "f4"),
            ("rot_2", "f4"),
            ("rot_3", "f4"),
        ]
    )
    return np.dtype(names)


def rgb_to_sh_dc(rgb: np.ndarray) -> np.ndarray:
    """Convert RGB in [0, 1] to official 3DGS DC SH coefficients."""

    c0 = 0.28209479177387814
    return (rgb - 0.5) / c0


def create_3dgs_records(
    xyz: np.ndarray,
    rgb: np.ndarray,
    opacity: float | np.ndarray = 0.85,
    scale: float | np.ndarray = 0.01,
    normals: np.ndarray | None = None,
) -> GaussianCloud:
    xyz = np.asarray(xyz, dtype=np.float32)
    rgb = np.asarray(rgb, dtype=np.float32)
    if xyz.ndim != 2 or xyz.shape[1] != 3:
        raise ValueError("xyz must have shape [N, 3]")
    if rgb.shape != xyz.shape:
        raise ValueError("rgb must have shape [N, 3]")
    rgb = np.clip(rgb, 0.0, 1.0)
    n = xyz.shape[0]
    data = np.zeros(n, dtype=default_3dgs_dtype())
    data["x"], data["y"], data["z"] = xyz[:, 0], xyz[:, 1], xyz[:, 2]
    if normals is not None:
        normals = np.asarray(normals, dtype=np.float32)
        data["nx"], data["ny"], data["nz"] = normals[:, 0], normals[:, 1], normals[:, 2]
    dc = rgb_to_sh_dc(rgb)
    data["f_dc_0"], data["f_dc_1"], data["f_dc_2"] = dc[:, 0], dc[:, 1], dc[:, 2]
    data["opacity"] = np.asarray(opacity, dtype=np.float32)
    log_scale = np.log(np.maximum(np.asarray(scale, dtype=np.float32), 1e-6))
    data["scale_0"] = log_scale
    data["scale_1"] = log_scale
    data["scale_2"] = log_scale
    data["rot_0"] = 1.0
    data["rot_1"] = 0.0
    data["rot_2"] = 0.0
    data["rot_3"] = 0.0
    return GaussianCloud(data)


def filter_cloud(cloud: GaussianCloud, min_opacity: float = 0.0, max_scale: float | None = None) -> GaussianCloud:
    mask = np.ones(cloud.count, dtype=bool)
    fields = cloud.fields
    if "opacity" in fields:
        mask &= cloud.data["opacity"] >= min_opacity
    if max_scale is not None and all(f"scale_{i}" in fields for i in range(3)):
        # Official 3DGS stores log scales.
        scales = np.exp(np.stack([cloud.data[f"scale_{i}"] for i in range(3)], axis=1))
        mask &= np.max(scales, axis=1) <= max_scale
    return GaussianCloud(cloud.data[mask].copy())
