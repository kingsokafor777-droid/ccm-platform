#!/usr/bin/env python3
"""Verify the wheel contains the platform validator and no source-only references."""

from __future__ import annotations

import zipfile
from pathlib import Path


def main() -> None:
    wheels = sorted(Path("dist").glob("ccm_platform-*.whl"))
    if len(wheels) != 1:
        raise SystemExit("expected exactly one ccm-platform wheel")
    with zipfile.ZipFile(wheels[0]) as archive:
        names = set(archive.namelist())
    required = {"ccm_platform/__init__.py", "ccm_platform/validator.py"}
    missing = required.difference(names)
    if missing:
        raise SystemExit(f"wheel missing required file(s): {', '.join(sorted(missing))}")
    forbidden = ("tests/", "fixtures/", ".github/")
    if any(name.startswith(forbidden) for name in names):
        raise SystemExit("wheel contains source-only test, fixture, or workflow material")
    print(f"VALID wheel={wheels[0].name} files={len(names)}")


if __name__ == "__main__":
    main()
