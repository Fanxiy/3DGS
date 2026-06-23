from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from PIL import Image


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Prepare a centered RGBA input image for Zero123.")
    parser.add_argument("--input", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--size", type=int, default=256)
    parser.add_argument("--remove-background", action="store_true")
    return parser.parse_args()


def _remove_background(image: Image.Image) -> Image.Image:
    try:
        from rembg import remove
    except ImportError as exc:
        raise RuntimeError("Install rembg or omit --remove-background") from exc
    return remove(image).convert("RGBA")


def _recenter_rgba(image: Image.Image, size: int) -> Image.Image:
    rgba = image.convert("RGBA")
    arr = np.asarray(rgba)
    alpha = arr[:, :, 3]
    ys, xs = np.where(alpha > 8)
    canvas = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    if len(xs) == 0 or len(ys) == 0:
        resized = rgba.resize((size, size), Image.LANCZOS)
        canvas.alpha_composite(resized)
        return canvas
    crop = rgba.crop((xs.min(), ys.min(), xs.max() + 1, ys.max() + 1))
    scale = 0.82 * size / max(crop.size)
    new_size = (max(1, int(crop.size[0] * scale)), max(1, int(crop.size[1] * scale)))
    crop = crop.resize(new_size, Image.LANCZOS)
    offset = ((size - new_size[0]) // 2, (size - new_size[1]) // 2)
    canvas.alpha_composite(crop, dest=offset)
    return canvas


def main() -> None:
    args = parse_args()
    image = Image.open(args.input).convert("RGBA")
    if args.remove_background:
        image = _remove_background(image)
    image = _recenter_rgba(image, args.size)
    out = Path(args.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    image.save(out)
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
