from __future__ import annotations

import math

import numpy as np

from .gaussian_ply import GaussianCloud


def euler_xyz_degrees_to_matrix(rotation_deg: list[float] | tuple[float, float, float]) -> np.ndarray:
    rx, ry, rz = [math.radians(float(v)) for v in rotation_deg]
    cx, sx = math.cos(rx), math.sin(rx)
    cy, sy = math.cos(ry), math.sin(ry)
    cz, sz = math.cos(rz), math.sin(rz)
    mx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]], dtype=np.float32)
    my = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]], dtype=np.float32)
    mz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]], dtype=np.float32)
    return mz @ my @ mx


def bottom_center_anchor(xyz: np.ndarray) -> np.ndarray:
    mins = xyz.min(axis=0)
    maxs = xyz.max(axis=0)
    return np.array([(mins[0] + maxs[0]) / 2.0, (mins[1] + maxs[1]) / 2.0, mins[2]], dtype=np.float32)


def center_anchor(xyz: np.ndarray) -> np.ndarray:
    return ((xyz.min(axis=0) + xyz.max(axis=0)) / 2.0).astype(np.float32)


def transform_cloud(
    cloud: GaussianCloud,
    translation: list[float],
    rotation_deg: list[float],
    scale: float,
    anchor: str = "bottom_center",
) -> GaussianCloud:
    out = cloud.copy()
    xyz = out.xyz.astype(np.float32)
    if anchor == "bottom_center":
        origin = bottom_center_anchor(xyz)
    elif anchor == "center":
        origin = center_anchor(xyz)
    elif anchor == "none":
        origin = np.zeros(3, dtype=np.float32)
    else:
        raise ValueError(f"Unsupported anchor: {anchor}")
    rot = euler_xyz_degrees_to_matrix(rotation_deg)
    xyz = (xyz - origin[None, :]) * float(scale)
    xyz = xyz @ rot.T
    xyz = xyz + np.asarray(translation, dtype=np.float32)[None, :]
    out.data["x"], out.data["y"], out.data["z"] = xyz[:, 0], xyz[:, 1], xyz[:, 2]
    for field in ("scale_0", "scale_1", "scale_2"):
        if field in out.fields:
            out.data[field] += math.log(max(float(scale), 1e-6))
    # Full quaternion composition is intentionally left to the official renderer.
    # For small inserted assets, position/scale alignment dominates visual placement.
    return out
