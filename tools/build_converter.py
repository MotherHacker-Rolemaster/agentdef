#!/usr/bin/env python3
"""Zip the current `agentdef` package for the browser converter.

docs/converter/index.html unpacks this zip in Pyodide, so it has to be rebuilt
whenever the package changes.

Usage:
    python tools/build_converter.py
"""

import argparse
import sys
import zipfile
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent


def package_files(package_dir: Path) -> list[Path]:
    """Every file of the package, without compiled caches."""
    return sorted(
        (
            p
            for p in package_dir.rglob("*")
            if p.is_file() and "__pycache__" not in p.parts and p.suffix not in (".pyc", ".pyo")
        ),
        key=lambda p: p.relative_to(package_dir).as_posix(),
    )


def build(package_dir: Path, output: Path) -> int:
    """Write the zip and return the number of files. Writes nothing if there are none."""
    files = package_files(package_dir)
    if not files:
        raise SystemExit(f"ERROR: no files to pack in {package_dir}; nothing written.")
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED) as z:
        for path in files:
            z.write(path, path.relative_to(package_dir.parent).as_posix())
    return len(files)


def main() -> int:
    parser = argparse.ArgumentParser(description="Build docs/converter/agentdef-pkg.zip.")
    parser.add_argument("--package", type=Path, default=REPO / "pysrc" / "agentdef")
    parser.add_argument("--output", type=Path, default=REPO / "docs" / "converter" / "agentdef-pkg.zip")
    args = parser.parse_args()

    count = build(args.package, args.output)
    print(f"Packed {count} files into {args.output}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
