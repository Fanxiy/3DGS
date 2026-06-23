from __future__ import annotations

import argparse
import json
from pathlib import Path

from .gaussian_ply import read_gaussian_ply


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Summarize Task 1 output files for the report.")
    parser.add_argument("--root", default=".")
    parser.add_argument("--output", default="outputs/metrics/artifact_summary.json")
    parser.add_argument("paths", nargs="+")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    root = Path(args.root).resolve()
    summary = {}
    for raw in args.paths:
        path = (root / raw).resolve() if not Path(raw).is_absolute() else Path(raw)
        item = {"exists": path.exists()}
        if path.exists():
            item["bytes"] = path.stat().st_size
            if path.suffix.lower() == ".ply":
                item["vertices"] = read_gaussian_ply(path).count
        summary[str(path.relative_to(root) if path.is_relative_to(root) else path)] = item
    out = root / args.output
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
