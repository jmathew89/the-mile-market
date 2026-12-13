#!/usr/bin/env python3
"""Publish only aggregate-safe outputs from a local Mile Market run.

The full analysis writes individual-level records and athlete estimates to
outputs/private/. This script copies a fixed whitelist of aggregate tables and
reports into outputs/public/ so row-level high-school records stay local.
"""
from __future__ import annotations

import argparse
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEFAULT_PRIVATE = ROOT / "outputs" / "private"
DEFAULT_PUBLIC = ROOT / "outputs" / "public"

# Deliberate allowlist. Do not add athlete-level or row-level files here.
PUBLIC_FILES = (
    "event_context_summary.csv",
    "level_descriptive_summary.csv",
    "model_parameters.csv",
    "model_validation_metrics.csv",
    "model_validation_summary.csv",
    "data_audit.md",
    "model_validation_report.md",
)


def build_public_outputs(private_dir: Path = DEFAULT_PRIVATE,
                         public_dir: Path = DEFAULT_PUBLIC) -> list[str]:
    """Copy the known aggregate outputs; never copy arbitrary private files."""
    missing = [name for name in PUBLIC_FILES if not (private_dir / name).is_file()]
    if missing:
        raise FileNotFoundError(
            "Missing expected private aggregate output(s): " + ", ".join(missing)
            + ". Run run_mile_market.py successfully first."
        )

    public_dir.mkdir(parents=True, exist_ok=True)
    for name in PUBLIC_FILES:
        shutil.copy2(private_dir / name, public_dir / name)
    return list(PUBLIC_FILES)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Copy only aggregate-safe outputs into outputs/public/"
    )
    parser.add_argument("--private-dir", type=Path, default=DEFAULT_PRIVATE,
                        help="Directory containing outputs from run_mile_market.py")
    parser.add_argument("--public-dir", type=Path, default=DEFAULT_PUBLIC,
                        help="Destination for aggregate-only public outputs")
    args = parser.parse_args()
    copied = build_public_outputs(args.private_dir, args.public_dir)
    print(f"Published {len(copied)} aggregate files to {args.public_dir}:")
    for name in copied:
        print(f"  {name}")
    print("No row-level or athlete-level files were copied.")


if __name__ == "__main__":
    main()
