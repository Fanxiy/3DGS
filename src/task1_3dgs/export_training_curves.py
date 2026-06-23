from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

import matplotlib.pyplot as plt


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Export report-ready training and validation curves.")
    parser.add_argument("--root", default=".")
    parser.add_argument("--runs-root", default="outputs/threestudio_runs")
    parser.add_argument("--output-dir", default="outputs/report_figures")
    return parser.parse_args()


def latest_metrics_csv(runs_root: Path, experiment: str, tag_prefix: str) -> tuple[Path, Path]:
    candidates = []
    for parsed in (runs_root / experiment).glob(f"{tag_prefix}*/configs/parsed.yaml"):
        run_dir = parsed.parents[1]
        metrics = run_dir / "csv_logs" / "version_0" / "metrics.csv"
        if metrics.exists():
            candidates.append((metrics.stat().st_mtime, run_dir, metrics))
    if not candidates:
        raise FileNotFoundError(f"No metrics.csv found for {experiment}/{tag_prefix}")
    _, run_dir, metrics = sorted(candidates)[-1]
    return run_dir, metrics


def read_series(metrics_csv: Path) -> dict[str, list[tuple[float, float]]]:
    series: dict[str, list[tuple[float, float]]] = {}
    with metrics_csv.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            step_raw = row.get("step") or row.get("trainer/global_step")
            if step_raw in (None, ""):
                continue
            try:
                step = float(step_raw)
            except ValueError:
                continue
            for key, value in row.items():
                if key in {"step", "epoch", "trainer/global_step"} or value in (None, ""):
                    continue
                try:
                    y = float(value)
                except ValueError:
                    continue
                series.setdefault(key, []).append((step, y))
    return series


def plot_group(series: dict[str, list[tuple[float, float]]], keys: list[str], title: str, ylabel: str, output: Path) -> list[str]:
    plotted = []
    plt.figure(figsize=(7.2, 4.2), dpi=180)
    for key in keys:
        if key not in series:
            continue
        points = sorted(series[key])
        if not points:
            continue
        xs, ys = zip(*points)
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


def wandb_runs_for_window(root: Path, run_dir: Path, next_run_dir: Path | None) -> list[str]:
    wandb_root = root / "external" / "threestudio" / "wandb"
    if not wandb_root.exists():
        return []
    start = run_dir.stat().st_mtime
    end = next_run_dir.stat().st_mtime if next_run_dir is not None else float("inf")
    matches = []
    for candidate in wandb_root.glob("offline-run-*"):
        if not candidate.is_dir():
            continue
        mtime = candidate.stat().st_mtime
        if start - 300 <= mtime < end:
            matches.append(candidate)
    return sorted(str(p.relative_to(root)) for p in matches)


def next_run_after(runs_root: Path, run_dir: Path) -> Path | None:
    runs = []
    for parsed in runs_root.glob("*/*/configs/parsed.yaml"):
        candidate = parsed.parents[1]
        if candidate.exists():
            runs.append(candidate)
    later = [p for p in runs if p.stat().st_mtime > run_dir.stat().st_mtime]
    return sorted(later, key=lambda p: p.stat().st_mtime)[0] if later else None


def export_for_asset(root: Path, runs_root: Path, output_dir: Path, asset: str, experiment: str, tag: str) -> dict:
    run_dir, metrics_csv = latest_metrics_csv(runs_root, experiment, tag)
    series = read_series(metrics_csv)
    loss_keys = [k for k in series if k.startswith("train/loss")]
    if "train/loss" in loss_keys:
        loss_keys = ["train/loss"] + [k for k in loss_keys if k != "train/loss"]
    val_keys = [k for k in series if k.startswith("val/")]
    loss_png = output_dir / f"{asset}_loss_curve.png"
    val_png = output_dir / f"{asset}_validation_curve.png"
    plotted_loss = plot_group(series, loss_keys[:8], f"{asset} training loss", "loss", loss_png)
    plotted_val = plot_group(series, val_keys, f"{asset} validation metrics", "metric value", val_png)
    wandb_dirs = sorted(str(p.relative_to(root)) for p in run_dir.glob("wandb/offline-run-*") if p.is_dir())
    wandb_dirs.extend(p for p in wandb_runs_for_window(root, run_dir, next_run_after(runs_root, run_dir)) if p not in wandb_dirs)
    return {
        "asset": asset,
        "run_dir": str(run_dir.relative_to(root)),
        "metrics_csv": str(metrics_csv.relative_to(root)),
        "wandb_offline_runs": wandb_dirs,
        "loss_curve": str(loss_png.relative_to(root)) if plotted_loss else None,
        "validation_curve": str(val_png.relative_to(root)) if plotted_val else None,
        "loss_series": plotted_loss,
        "validation_series": plotted_val,
    }


def main() -> None:
    args = parse_args()
    root = Path(args.root).resolve()
    runs_root = (root / args.runs_root).resolve()
    output_dir = (root / args.output_dir).resolve()
    summary = {
        "object_b": export_for_asset(root, runs_root, output_dir, "object_b", "dreamfusion-sd", "object_b_threestudio_sds"),
        "object_c": export_for_asset(root, runs_root, output_dir, "object_c", "zero123", "object_c_zero123_single_image"),
    }
    out = root / "outputs" / "metrics" / "training_curve_summary.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
