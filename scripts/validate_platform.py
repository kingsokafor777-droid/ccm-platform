#!/usr/bin/env python3
"""Validate platform references without starting containers or infrastructure."""

from __future__ import annotations

import json
from pathlib import Path

from ccm_platform import validate_repository


def main() -> None:
    root = Path(__file__).resolve().parents[1]
    print(json.dumps(validate_repository(root), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
