#!/usr/bin/env python3
"""Render the deterministic platform-reference inventory fixture."""

from __future__ import annotations

import json
from pathlib import Path

from ccm_platform import validate_repository


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    destination = root / "fixtures" / "reference-inventory.json"
    destination.write_text(
        json.dumps(validate_repository(root), indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
