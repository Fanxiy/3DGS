from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Collect official 3DGS metric files into one report JSON.")
    parser.add_argument("--root", default=".")
    parser.add_argument("--output", default="outputs/metrics/report_metrics.json")
    return parser.parse_args()


def _read_json(path: Path) -> Any:
    if not path.exists():
        return None
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {"error": f"Could not parse {path}"}


def _candidate_metrics(model_dir: Path) -> dict[str, Any]:
    candidates = [
        model_dir / "results.json",
        model_dir / "metrics.json",
        model_dir / "test" / "ours_30000" / "results.json",
        model_dir / "train" / "ours_30000" / "results.json",
    ]
    found = {}
    for path in candidates:
        value = _read_json(path)
        if value is not None:
            found[str(path)] = value
    return found


def main() -> None:
    args = parse_args()
    root = Path(args.root).resolve()
    metrics = {
        "object_a": _candidate_metrics(root / "outputs/object_a/gaussian_model"),
        "background": _candidate_metrics(root / "outputs/background/garden_3dgs"),
        "fusion": _read_json(root / "outputs/metrics/fusion_summary.json"),
        "artifacts": _read_json(root / "outputs/metrics/artifact_summary.json"),
    }
    out = root / args.output
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(metrics, indent=2), encoding="utf-8")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
