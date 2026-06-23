from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml


def load_yaml(path: str | Path) -> dict[str, Any]:
    with Path(path).open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return data or {}


def project_path(root: str | Path, path: str | Path) -> Path:
    p = Path(path)
    if p.is_absolute():
        return p
    return Path(root) / p
