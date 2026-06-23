from __future__ import annotations

import argparse
import shutil
import subprocess
from pathlib import Path

import imageio.v2 as imageio


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Pack rendered frames into an MP4 video.")
    parser.add_argument("--frames-dir", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--fps", type=int, default=30)
    parser.add_argument("--pattern", default="*.png")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    frames = sorted(Path(args.frames_dir).glob(args.pattern))
    if not frames:
        raise FileNotFoundError(f"No frames matching {args.pattern} in {args.frames_dir}")
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    ffmpeg = shutil.which("ffmpeg")
    if ffmpeg and args.pattern == "*.png":
        subprocess.run(
            [
                ffmpeg,
                "-y",
                "-framerate",
                str(args.fps),
                "-i",
                str(Path(args.frames_dir) / "%05d.png"),
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                "-crf",
                "18",
                str(out),
            ],
            check=True,
        )
    else:
        with imageio.get_writer(out, fps=args.fps, codec="libx264", quality=8, format="FFMPEG") as writer:
            for frame in frames:
                writer.append_data(imageio.imread(frame))
    print(f"Wrote {len(frames)} frames to {out}")


if __name__ == "__main__":
    main()
