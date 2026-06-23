from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Record asset provenance for the HW3 Task 1 report.")
    parser.add_argument("--asset", required=True)
    parser.add_argument("--method", required=True)
    parser.add_argument("--input", required=True)
    parser.add_argument("--source", required=True)
    parser.add_argument("--output", action="append", default=[])
    parser.add_argument("--note", default="")
    parser.add_argument("--root", default=".")
    parser.add_argument(
        "--extra",
        action="append",
        default=[],
        help="Additional key=value metadata fields.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    root = Path(args.root).resolve()
    metrics_dir = root / "outputs" / "metrics"
    metrics_dir.mkdir(parents=True, exist_ok=True)
    extra = {}
    for item in args.extra:
        if "=" not in item:
            raise ValueError(f"--extra must be key=value, got: {item}")
        key, value = item.split("=", 1)
        if value.isdigit():
            extra[key] = int(value)
        else:
            try:
                extra[key] = float(value)
            except ValueError:
                extra[key] = value

    record = {
        "asset": args.asset,
        "method": args.method,
        "input": args.input,
        "source": args.source,
        "outputs": args.output,
        "note": args.note,
        **extra,
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
    }
    out = metrics_dir / f"{args.asset}_metadata.json"
    out.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {out}")


if __name__ == "__main__":
    main()
