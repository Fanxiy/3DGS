from __future__ import annotations

import argparse
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path

import imageio.v2 as imageio
import numpy as np

from .config import load_yaml, project_path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Render a roaming video from a merged 3DGS scene.")
    parser.add_argument("--root", default=".")
    parser.add_argument("--config", default="configs/fusion.yaml")
    parser.add_argument("--merged-ply", default=None)
    parser.add_argument("--background-model", default=None)
    parser.add_argument("--output-model", default=None)
    parser.add_argument("--frames-dir", default=None)
    parser.add_argument("--output-video", default=None)
    parser.add_argument("--iteration", type=int, default=30000)
    parser.add_argument("--fps", type=int, default=None)
    return parser.parse_args()


def _append_gaussian_splatting_to_path(root: Path) -> Path:
    gs_root = root / "external" / "gaussian-splatting"
    if not gs_root.exists():
        raise FileNotFoundError(f"Missing gaussian-splatting repository: {gs_root}")
    if str(gs_root) not in sys.path:
        sys.path.insert(0, str(gs_root))
    return gs_root


def _normalize(vec: np.ndarray) -> np.ndarray:
    norm = np.linalg.norm(vec)
    if norm < 1e-8:
        raise ValueError("Cannot normalize near-zero vector.")
    return vec / norm


def _camera_axes(position: np.ndarray, look_at: np.ndarray, up_hint: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    forward = _normalize(look_at - position)
    right = np.cross(forward, up_hint)
    if np.linalg.norm(right) < 1e-8:
        fallback = np.array([1.0, 0.0, 0.0], dtype=np.float32)
        if abs(float(np.dot(forward, fallback))) > 0.95:
            fallback = np.array([0.0, 0.0, 1.0], dtype=np.float32)
        right = np.cross(forward, fallback)
    right = _normalize(right)
    down = _normalize(np.cross(forward, right))
    return right.astype(np.float32), down.astype(np.float32), forward.astype(np.float32)


def _load_reference_cameras(cameras_json: Path) -> list[dict]:
    with cameras_json.open("r", encoding="utf-8") as f:
        cameras = json.load(f)
    if not isinstance(cameras, list) or not cameras:
        raise ValueError(f"Camera file is empty or invalid: {cameras_json}")
    return cameras


def _build_circle_positions(cfg: dict, reference_cameras: list[dict]) -> tuple[list[np.ndarray], dict]:
    positions = np.array([cam["position"] for cam in reference_cameras], dtype=np.float32)
    path_cfg = cfg["camera_path"]
    num_frames = int(path_cfg.get("num_frames", 300))
    radius = float(path_cfg.get("radius", np.linalg.norm(positions[:, [0, 2]], axis=1).mean()))
    height = float(path_cfg.get("height", float(np.median(positions[:, 1]))))
    angle_offset = math.radians(float(path_cfg.get("angle_offset_deg", 0.0)))
    sweep = math.radians(float(path_cfg.get("sweep_deg", 360.0)))
    look_at = np.array(path_cfg["look_at"], dtype=np.float32)

    if num_frames <= 1:
        angles = np.array([angle_offset], dtype=np.float32)
    else:
        angles = np.linspace(angle_offset, angle_offset + sweep, num_frames, dtype=np.float32)

    path = []
    for theta in angles:
        path.append(
            np.array(
                [
                    look_at[0] + radius * math.cos(float(theta)),
                    height,
                    look_at[2] + radius * math.sin(float(theta)),
                ],
                dtype=np.float32,
            )
        )
    meta = {
        "num_frames": num_frames,
        "radius": radius,
        "height": height,
        "angle_offset_deg": float(path_cfg.get("angle_offset_deg", 0.0)),
        "sweep_deg": float(path_cfg.get("sweep_deg", 360.0)),
        "look_at": look_at.tolist(),
    }
    return path, meta


def _copy_render_metadata(background_model: Path, merged_ply: Path, output_model: Path, iteration: int) -> None:
    output_model.mkdir(parents=True, exist_ok=True)
    for name in ("cfg_args", "cameras.json", "input.ply"):
        src = background_model / name
        if src.exists():
            shutil.copy2(src, output_model / name)
    point_cloud_dir = output_model / "point_cloud" / f"iteration_{iteration}"
    point_cloud_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(merged_ply, point_cloud_dir / "point_cloud.ply")


def _write_roaming_dataset(
    dataset_dir: Path,
    cfg: dict,
    reference_cameras: list[dict],
) -> dict:
    path_cfg = cfg["camera_path"]
    ref0 = reference_cameras[0]
    width = int(path_cfg.get("image_width", path_cfg.get("width", ref0["width"])))
    configured_height = path_cfg.get("image_height")
    if configured_height is None:
        height = int(round(width * float(ref0["height"]) / float(ref0["width"])))
    else:
        height = int(configured_height)
    if height <= 0:
        height = int(round(width * float(ref0["height"]) / float(ref0["width"])))
    fx = float(ref0["fx"]) * width / float(ref0["width"])
    fovx = 2.0 * math.atan(width / (2.0 * fx))

    ref_positions = np.array([cam["position"] for cam in reference_cameras], dtype=np.float32)
    up_hint = np.median([-np.array(cam["rotation"], dtype=np.float32)[:, 1] for cam in reference_cameras], axis=0)
    if np.linalg.norm(up_hint) < 1e-8:
        up_hint = np.array([0.0, -1.0, 0.0], dtype=np.float32)
    up_hint = _normalize(up_hint.astype(np.float32))

    look_at = np.array(path_cfg["look_at"], dtype=np.float32)
    path_positions, meta = _build_circle_positions(cfg, reference_cameras)

    if dataset_dir.exists():
        shutil.rmtree(dataset_dir)
    images_dir = dataset_dir / "images"
    images_dir.mkdir(parents=True, exist_ok=True)

    frames = []
    blank = np.zeros((height, width, 3), dtype=np.uint8)
    for idx, position in enumerate(path_positions):
        right, down, forward = _camera_axes(position, look_at, up_hint)
        c2w_colmap = np.eye(4, dtype=np.float32)
        c2w_colmap[:3, :3] = np.stack([right, down, forward], axis=1)
        c2w_colmap[:3, 3] = position

        # The official loader flips Blender/OpenGL Y/Z into COLMAP coordinates.
        c2w_blender = c2w_colmap.copy()
        c2w_blender[:3, 1:3] *= -1.0

        stem = f"{idx:05d}"
        imageio.imwrite(images_dir / f"{stem}.png", blank)
        frames.append({"file_path": f"images/{stem}", "transform_matrix": c2w_blender.tolist()})

    transforms = {"camera_angle_x": fovx, "frames": frames}
    for name in ("transforms_train.json", "transforms_test.json"):
        (dataset_dir / name).write_text(json.dumps(transforms if name.endswith("train.json") else {"camera_angle_x": fovx, "frames": []}, indent=2), encoding="utf-8")

    meta = {
        **meta,
        "width": width,
        "height": height,
        "fx_scaled": fx,
        "camera_angle_x": fovx,
        "reference_camera_count": len(reference_cameras),
        "reference_position_bounds": {
            "min": ref_positions.min(axis=0).tolist(),
            "max": ref_positions.max(axis=0).tolist(),
        },
        "dataset_dir": str(dataset_dir),
    }
    (dataset_dir / "roaming_path.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return meta


def _save_frames_to_video(frames_dir: Path, output_video: Path, fps: int) -> int:
    frames = sorted(frames_dir.glob("*.png"))
    if not frames:
        raise FileNotFoundError(f"No rendered frames found in {frames_dir}")
    output_video.parent.mkdir(parents=True, exist_ok=True)
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg:
        subprocess.run(
            [
                ffmpeg,
                "-y",
                "-framerate",
                str(fps),
                "-i",
                str(frames_dir / "%05d.png"),
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                "-crf",
                "18",
                str(output_video),
            ],
            check=True,
        )
    else:
        with imageio.get_writer(output_video, fps=fps, codec="libx264", quality=8, format="FFMPEG") as writer:
            for frame in frames:
                writer.append_data(imageio.imread(frame))
    return len(frames)


def main() -> None:
    args = parse_args()
    root = Path(args.root).resolve()
    cfg = load_yaml(project_path(root, args.config))
    gs_root = _append_gaussian_splatting_to_path(root)

    merged_ply = project_path(root, args.merged_ply or cfg["output"]["merged_ply"]).resolve()
    background_model = project_path(root, args.background_model or "outputs/background/garden_3dgs").resolve()
    output_model = project_path(root, args.output_model or "outputs/fusion/merged_model_for_render").resolve()
    output_video = project_path(root, args.output_video or cfg["output"]["video"]).resolve()
    frames_dir = project_path(root, args.frames_dir or "outputs/fusion/merged_model_for_render/train/ours_30000/renders").resolve()
    fps = int(args.fps or cfg.get("camera_path", {}).get("fps", 30))

    _copy_render_metadata(background_model, merged_ply, output_model, args.iteration)

    reference_cameras = _load_reference_cameras(project_path(root, cfg["camera_path"]["source_cameras_json"]))
    dataset_dir = project_path(root, "data/fusion/roaming_cameras").resolve()
    meta = _write_roaming_dataset(dataset_dir, cfg, reference_cameras)
    (output_model / "roaming_path.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")

    old_train = output_model / "train"
    old_test = output_model / "test"
    for old_dir in (old_train, old_test):
        if old_dir.exists():
            shutil.rmtree(old_dir)

    command = [
        sys.executable,
        str(gs_root / "render.py"),
        "-m",
        str(output_model),
        "-s",
        str(dataset_dir),
        "--iteration",
        str(args.iteration),
        "--skip_test",
        "--resolution",
        "1",
    ]
    subprocess.run(command, check=True)

    frame_count = _save_frames_to_video(frames_dir, output_video, fps)
    print(f"Rendered {frame_count} roaming frames to {frames_dir}")
    print(f"Wrote roaming video to {output_video}")
    print(f"Copied merged model to {output_model}")
    print(f"Using gaussian-splatting from {gs_root}")


if __name__ == "__main__":
    main()
