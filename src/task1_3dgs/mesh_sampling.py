from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image
import trimesh


def _load_texture(texture_path: str | Path | None) -> np.ndarray | None:
    if texture_path is None:
        return None
    texture = Image.open(texture_path).convert("RGB")
    return np.asarray(texture, dtype=np.float32) / 255.0


def _sample_texture(texture: np.ndarray, uv: np.ndarray) -> np.ndarray:
    uv = uv.copy()
    uv[:, 0] = uv[:, 0] % 1.0
    uv[:, 1] = uv[:, 1] % 1.0
    h, w = texture.shape[:2]
    x = np.clip((uv[:, 0] * (w - 1)).round().astype(np.int64), 0, w - 1)
    y = np.clip(((1.0 - uv[:, 1]) * (h - 1)).round().astype(np.int64), 0, h - 1)
    return texture[y, x]


def sample_mesh_surface(
    mesh_path: str | Path,
    texture_path: str | Path | None,
    count: int,
    seed: int = 42,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    mesh = trimesh.load(mesh_path, force="mesh", process=False)
    if mesh.vertices.size == 0 or mesh.faces.size == 0:
        raise ValueError(f"{mesh_path} does not contain a valid triangle mesh")
    rng = np.random.default_rng(seed)
    faces = np.asarray(mesh.faces)
    vertices = np.asarray(mesh.vertices, dtype=np.float32)
    tri = vertices[faces]
    face_area = trimesh.triangles.area(tri)
    probs = face_area / np.maximum(face_area.sum(), 1e-12)
    face_idx = rng.choice(len(faces), size=count, p=probs)
    chosen = tri[face_idx]
    r1 = np.sqrt(rng.random(count, dtype=np.float32))
    r2 = rng.random(count, dtype=np.float32)
    bary = np.stack([1.0 - r1, r1 * (1.0 - r2), r1 * r2], axis=1).astype(np.float32)
    xyz = (chosen * bary[:, :, None]).sum(axis=1)
    normals = np.asarray(mesh.face_normals[face_idx], dtype=np.float32)
    texture = _load_texture(texture_path)
    colors = None
    if texture is not None and hasattr(mesh.visual, "uv") and mesh.visual.uv is not None:
        uv_vertices = np.asarray(mesh.visual.uv, dtype=np.float32)
        uv_faces = uv_vertices[faces[face_idx]]
        uv = (uv_faces * bary[:, :, None]).sum(axis=1)
        colors = _sample_texture(texture, uv)
    if colors is None:
        if hasattr(mesh.visual, "vertex_colors") and len(mesh.visual.vertex_colors) == len(vertices):
            vcols = np.asarray(mesh.visual.vertex_colors[:, :3], dtype=np.float32) / 255.0
            colors = (vcols[faces[face_idx]] * bary[:, :, None]).sum(axis=1)
        else:
            colors = np.full((count, 3), 0.7, dtype=np.float32)
    local_scale = np.sqrt(face_area[face_idx] / np.pi).astype(np.float32)
    return xyz.astype(np.float32), colors.astype(np.float32), normals, local_scale
