from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Export Object A 3DGS training curves from TensorBoard events.")
    parser.add_argument("--root", default=".")
    parser.add_argument("--model-dir", default="outputs/object_a/gaussian_model")
    parser.add_argument("--output-dir", default="outputs/report_figures")
    return parser.parse_args()


def load_scalars(model_dir: Path) -> dict[str, list[tuple[int, float]]]:
    train_csv = model_dir / "train_metrics.csv"
    eval_csv = model_dir / "eval_metrics.csv"
    if not train_csv.exists():
        raise FileNotFoundError(f"Missing training CSV: {train_csv}")
    if not eval_csv.exists():
        raise FileNotFoundError(f"Missing evaluation CSV: {eval_csv}")
    scalars: dict[str, list[tuple[int, float]]] = {}

    with train_csv.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            step = int(row["iteration"])
            for key, col in [
                ("train/total_loss", "total_loss"),
                ("train/l1_loss", "l1_loss"),
                ("train/depth_loss", "depth_loss"),
                ("train/iter_time_ms", "iter_time_ms"),
                ("scene/total_points", "total_points"),
            ]:
                scalars.setdefault(key, []).append((step, float(row[col])))

    with eval_csv.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            step = int(row["iteration"])
            split = row["split"]
            scalars.setdefault(f"{split}/l1_loss", []).append((step, float(row["l1_loss"])))
            scalars.setdefault(f"{split}/psnr", []).append((step, float(row["psnr"])))
            scalars.setdefault("scene/opacity_mean", []).append((step, float(row["opacity_mean"])))
            scalars.setdefault("scene/opacity_std", []).append((step, float(row["opacity_std"])))
    return scalars


def plot_group(series: dict[str, list[tuple[int, float]]], keys: list[str], title: str, ylabel: str, output: Path) -> list[str]:
    plotted = []
    plt.figure(figsize=(7.2, 4.2), dpi=180)
    for key in keys:
        if key not in series or not series[key]:
            continue
        xs, ys = zip(*sorted(series[key]))
        plt.plot(xs, ys, label=key)
        plotted.append(key)
    if not plotted:
        plt.close()
        return []
    plt.title(title)
    plt.xlabel("training step")
    plt.ylabel(ylabel)
    plt.grid(True, alpha=0.25)
    plt.legend(fontsize=8)
    output.parent.mkdir(parents=True, exist_ok=True)
    plt.tight_layout()
    plt.savefig(output)
    plt.close()
    return plotted


def main() -> None:
    args = parse_args()
    root = Path(args.root).resolve()
    model_dir = (root / args.model_dir).resolve()
    output_dir = (root / args.output_dir).resolve()
    series = load_scalars(model_dir)
    loss_keys = [
        "train/total_loss",
        "train/l1_loss",
        "train/depth_loss",
    ]
    val_keys = [
        "test/l1_loss",
        "test/psnr",
        "train/l1_loss",
        "train/psnr",
        "scene/total_points",
    ]
    loss_png = output_dir / "object_a_loss_curve.png"
    val_png = output_dir / "object_a_validation_curve.png"
    plotted_loss = plot_group(series, loss_keys, "object_a training loss", "loss", loss_png)
    plotted_val = plot_group(series, val_keys, "object_a validation metrics", "metric value", val_png)
    summary = {
        "asset": "object_a",
        "model_dir": str(model_dir.relative_to(root)),
        "train_csv": str(train_csv.relative_to(root)) if (train_csv := model_dir / "train_metrics.csv").exists() else None,
        "eval_csv": str(eval_csv.relative_to(root)) if (eval_csv := model_dir / "eval_metrics.csv").exists() else None,
        "loss_curve": str(loss_png.relative_to(root)) if plotted_loss else None,
        "validation_curve": str(val_png.relative_to(root)) if plotted_val else None,
        "loss_series": plotted_loss,
        "validation_series": plotted_val,
    }
    out = root / "outputs" / "metrics" / "object_a_curve_summary.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
