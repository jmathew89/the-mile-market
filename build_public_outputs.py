#!/usr/bin/env python3
"""Publish only approved aggregate outputs from a local Mile Market run.

The full analysis writes individual-level records and athlete estimates to
outputs/private/. This exporter copies a fixed allowlist, withholds individual
high-school extrema in public summary tables, and removes stale unapproved files.
"""
from __future__ import annotations

import argparse
import csv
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
PUBLIC_STATIC_FILES = {"README.md"}
HIGH_SCHOOL_EXTREMA_FILES = {
    "event_context_summary.csv",
    "level_descriptive_summary.csv",
}


def _write_csv_with_privacy_filter(source: Path, destination: Path) -> None:
    """Copy an aggregate CSV, blanking high-school min/max times."""
    with source.open("r", newline="", encoding="utf-8-sig") as infile:
        reader = csv.DictReader(infile)
        if not reader.fieldnames:
            raise ValueError(f"CSV has no header: {source}")
        rows = list(reader)
        fields = list(reader.fieldnames)

    for row in rows:
        if row.get("CompetitionLevel") == "High School":
            if "FastestTimeSec" in fields:
                row["FastestTimeSec"] = ""
            if "SlowestTimeSec" in fields:
                row["SlowestTimeSec"] = ""

    with destination.open("w", newline="", encoding="utf-8") as outfile:
        writer = csv.DictWriter(outfile, fieldnames=fields, extrasaction="ignore", lineterminator="\r\n")
        writer.writeheader()
        writer.writerows(rows)


def build_public_outputs(private_dir: Path = DEFAULT_PRIVATE,
                         public_dir: Path = DEFAULT_PUBLIC) -> list[str]:
    """Copy only allowlisted aggregate outputs and clear stale public files."""
    missing = [name for name in PUBLIC_FILES if not (private_dir / name).is_file()]
    if missing:
        raise FileNotFoundError(
            "Missing expected private aggregate output(s): " + ", ".join(missing)
            + ". Run run_mile_market.py successfully first."
        )

    public_dir.mkdir(parents=True, exist_ok=True)

    # Keep the human-written index, but remove any stale files/directories that
    # are not part of the approved public output set.
    allowed = set(PUBLIC_FILES) | PUBLIC_STATIC_FILES
    for child in public_dir.iterdir():
        if child.name in allowed:
            continue
        if child.is_dir() and not child.is_symlink():
            shutil.rmtree(child)
        else:
            child.unlink()

    for name in PUBLIC_FILES:
        source = private_dir / name
        destination = public_dir / name
        if name in HIGH_SCHOOL_EXTREMA_FILES:
            _write_csv_with_privacy_filter(source, destination)
        else:
            shutil.copy2(source, destination)
    return list(PUBLIC_FILES)


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Copy approved aggregate outputs into outputs/public/"
    )
    parser.add_argument("--private-dir", type=Path, default=DEFAULT_PRIVATE,
                        help="Directory containing outputs from run_mile_market.py")
    parser.add_argument("--public-dir", type=Path, default=DEFAULT_PUBLIC,
                        help="Destination for aggregate-only public outputs")
    args = parser.parse_args()
    copied = build_public_outputs(args.private_dir, args.public_dir)
    print(f"Published {len(copied)} approved aggregate files to {args.public_dir}:")
    for name in copied:
        print(f"  {name}")
    print("High-school fastest/slowest times were withheld; stale unapproved files were removed.")


if __name__ == "__main__":
    main()
