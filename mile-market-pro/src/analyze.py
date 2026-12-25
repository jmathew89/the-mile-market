#!/usr/bin/env python3
"""Audit professional road-mile results and run a chronological EMA comparison."""

from __future__ import annotations

import argparse
import csv
import math
import re
import statistics
from collections import defaultdict
from pathlib import Path
from typing import Any

ALPHA_GRID = [round(value / 10, 1) for value in range(1, 10)]


def read_csv(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def parse_time_text(value: str) -> float:
    """Convert a mile mark such as 3:55.8h to seconds."""
    match = re.fullmatch(r"\s*(\d+):(\d+(?:\.\d+)?)(?:[A-Za-z]*)\s*", value or "")
    if not match:
        raise ValueError(f"Could not parse mile time: {value!r}")
    minutes = int(match.group(1))
    seconds = float(match.group(2))
    if seconds < 0 or seconds >= 60:
        raise ValueError(f"Invalid seconds in mile time: {value!r}")
    return minutes * 60 + seconds


def load_and_validate(events_path: Path, results_path: Path) -> tuple[list[dict[str, Any]], list[dict[str, str]]]:
    events = read_csv(events_path)
    results_raw = read_csv(results_path)
    event_by_id = {row.get("event_id", "").strip(): row for row in events}
    if not event_by_id or "" in event_by_id:
        raise ValueError("events.csv must contain non-empty, unique event_id values")
    if len(event_by_id) != len(events):
        raise ValueError("events.csv contains duplicate event_id values")

    required = ["event_id", "sex", "place", "athlete_name", "athlete_id", "country"]
    cleaned: list[dict[str, Any]] = []
    seen_athlete_event: set[tuple[str, str, str]] = set()
    seen_place: set[tuple[str, str, int]] = set()

    for line_number, row in enumerate(results_raw, start=2):
        missing = [field for field in required if not row.get(field, "").strip()]
        if missing:
            raise ValueError(f"results.csv line {line_number} is missing: {', '.join(missing)}")
        event_id = row["event_id"].strip()
        if event_id not in event_by_id:
            raise ValueError(f"Unknown event_id on results.csv line {line_number}: {event_id}")
        sex = row["sex"].strip().upper()
        if sex not in {"M", "F"}:
            raise ValueError(f"Sex must be M or F on results.csv line {line_number}")
        try:
            place = int(row["place"])
        except ValueError as exc:
            raise ValueError(f"Invalid place on results.csv line {line_number}") from exc
        if place < 1:
            raise ValueError(f"Place must be positive on results.csv line {line_number}")

        time_text = row.get("mark_text", "").strip()
        seconds_text = row.get("time_seconds", "").strip()
        if seconds_text:
            try:
                time_seconds = float(seconds_text)
            except ValueError as exc:
                raise ValueError(f"Invalid time_seconds on results.csv line {line_number}") from exc
        else:
            time_seconds = parse_time_text(time_text)
        if not math.isfinite(time_seconds) or time_seconds <= 0:
            raise ValueError(f"Time must be a positive finite number on results.csv line {line_number}")

        athlete_id = row["athlete_id"].strip()
        athlete_event_key = (event_id, sex, athlete_id)
        place_key = (event_id, sex, place)
        if athlete_event_key in seen_athlete_event:
            raise ValueError(f"Duplicate athlete in the same event on results.csv line {line_number}")
        if place_key in seen_place:
            raise ValueError(f"Duplicate place in the same event on results.csv line {line_number}")
        seen_athlete_event.add(athlete_event_key)
        seen_place.add(place_key)

        event = event_by_id[event_id]
        cleaned.append({
            **row,
            "event_id": event_id,
            "sex": sex,
            "place": place,
            "athlete_id": athlete_id,
            "athlete_name": row["athlete_name"].strip(),
            "country": row["country"].strip().upper(),
            "event_date": event["event_date"],
            "year": int(event["year"]),
            "time_seconds": time_seconds,
        })

    return cleaned, events


def add_race_relative_scores(results: list[dict[str, Any]]) -> list[dict[str, Any]]:
    groups: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in results:
        groups[(row["event_id"], row["sex"])].append(row)

    scored: list[dict[str, Any]] = []
    for key, group in groups.items():
        if len(group) < 3:
            raise ValueError(f"Race field {key} has fewer than 3 finishers; score is too unstable")
        times = [row["time_seconds"] for row in group]
        mean_time = statistics.mean(times)
        sd_time = statistics.stdev(times)
        if sd_time == 0:
            raise ValueError(f"Race field {key} has zero time variation")
        for row in group:
            scored.append({
                **row,
                "field_size": len(group),
                "field_mean_seconds": mean_time,
                "field_sd_seconds": sd_time,
                "z_score": (mean_time - row["time_seconds"]) / sd_time,
            })
    return scored


def summarize_errors(actual: list[float], predicted: list[float]) -> dict[str, float | int]:
    if not actual:
        return {"predictions": 0, "mae": math.nan, "rmse": math.nan, "mean_error": math.nan}
    errors = [prediction - target for prediction, target in zip(predicted, actual)]
    return {
        "predictions": len(actual),
        "mae": statistics.mean(abs(error) for error in errors),
        "rmse": math.sqrt(statistics.mean(error * error for error in errors)),
        "mean_error": statistics.mean(errors),
    }


def ema(history: list[float], alpha: float) -> float:
    if not history:
        raise ValueError("EMA requires at least one previous result")
    estimate = history[0]
    for value in history[1:]:
        estimate = alpha * value + (1 - alpha) * estimate
    return estimate


def predict_year(scored: list[dict[str, Any]], year: int, alpha: float) -> dict[str, dict[str, Any]]:
    """Walk forward through one year, using only earlier race results."""
    history: dict[tuple[str, str], list[float]] = defaultdict(list)
    earlier = sorted(
        (row for row in scored if row["year"] < year),
        key=lambda row: (row["event_date"], row["event_id"], row["sex"], row["place"]),
    )
    for row in earlier:
        history[(row["sex"], row["athlete_id"])].append(row["z_score"])

    targets = sorted(
        (row for row in scored if row["year"] == year),
        key=lambda row: (row["event_date"], row["event_id"], row["sex"], row["place"]),
    )
    predictions: dict[str, dict[str, Any]] = {
        "last_result": {"actual": [], "predicted": [], "athletes": set()},
        "historical_average": {"actual": [], "predicted": [], "athletes": set()},
        "ema": {"actual": [], "predicted": [], "athletes": set()},
    }

    race_groups: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for row in targets:
        race_groups[(row["event_id"], row["sex"])].append(row)

    ordered_races = sorted(
        race_groups.items(),
        key=lambda item: (item[1][0]["event_date"], item[0][0], item[0][1]),
    )
    for _, race_rows in ordered_races:
        pending_updates: list[tuple[tuple[str, str], float]] = []
        for row in race_rows:
            key = (row["sex"], row["athlete_id"])
            prior = history.get(key, [])
            if prior:
                actual = row["z_score"]
                estimates = {
                    "last_result": prior[-1],
                    "historical_average": statistics.mean(prior),
                    "ema": ema(prior, alpha),
                }
                for model, estimate in estimates.items():
                    predictions[model]["actual"].append(actual)
                    predictions[model]["predicted"].append(estimate)
                    predictions[model]["athletes"].add(row["athlete_id"])
            pending_updates.append((key, row["z_score"]))
        for key, score in pending_updates:
            history[key].append(score)

    return predictions


def audit_report(scored: list[dict[str, Any]], events: list[dict[str, str]]) -> str:
    event_contexts = {(row["event_id"], row["sex"]) for row in scored}
    athlete_ids = {row["athlete_id"] for row in scored}
    counts: dict[str, int] = defaultdict(int)
    for row in scored:
        counts[row["athlete_id"]] += 1
    repeaters = sum(count >= 2 for count in counts.values())
    repeated_3 = sum(count >= 3 for count in counts.values())
    lines = [
        "# Initial data audit",
        "",
        f"- Event editions listed: {len(events)}",
        f"- Race fields with results: {len(event_contexts)}",
        f"- Performance rows: {len(scored)}",
        f"- Matched athlete IDs: {len(athlete_ids)}",
        f"- Athletes with 2+ results: {repeaters}",
        f"- Athletes with 3+ results: {repeated_3}",
        "",
        "## Field sizes",
        "",
        "| Event | Sex | Finishers |",
        "|---|---:|---:|",
    ]
    field_counts: dict[tuple[str, str], int] = defaultdict(int)
    for row in scored:
        field_counts[(row["event_id"], row["sex"])] += 1
    for (event_id, sex), count in sorted(field_counts.items()):
        lines.append(f"| {event_id} | {sex} | {count} |")
    lines.extend([
        "",
        "This audit describes only the rows present in results.csv. It does not claim that a field is complete unless every official finisher has been checked against its source page.",
        "",
    ])
    return "\n".join(lines)


def write_csv(path: Path, rows: list[dict[str, Any]], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def run(results_path: Path, events_path: Path, output_dir: Path) -> None:
    results, events = load_and_validate(events_path, results_path)
    scored = add_race_relative_scores(results)
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "data_audit.md").write_text(audit_report(scored, events), encoding="utf-8")

    tuning_rows: list[dict[str, Any]] = []
    for alpha in ALPHA_GRID:
        predictions = predict_year(scored, 2025, alpha)["ema"]
        summary = summarize_errors(predictions["actual"], predictions["predicted"])
        tuning_rows.append({"alpha": alpha, **summary, "unique_athletes": len(predictions["athletes"])})
    valid_tuning = [row for row in tuning_rows if row["predictions"]]
    if not valid_tuning:
        raise ValueError("No 2025 validation predictions. A runner needs an earlier result.")
    best_alpha = min(
        valid_tuning,
        key=lambda row: (row["mae"], abs(row["alpha"] - 0.5), row["alpha"]),
    )["alpha"]
    write_csv(
        output_dir / "alpha_tuning_2025.csv",
        tuning_rows,
        ["alpha", "predictions", "unique_athletes", "mae", "rmse", "mean_error"],
    )

    metric_rows: list[dict[str, Any]] = []
    for year in (2025, 2026):
        year_predictions = predict_year(scored, year, best_alpha)
        for model, values in year_predictions.items():
            summary = summarize_errors(values["actual"], values["predicted"])
            metric_rows.append({
                "year": year,
                "model": model,
                "alpha": best_alpha if model == "ema" else "",
                **summary,
                "unique_athletes": len(values["athletes"]),
            })
    write_csv(
        output_dir / "model_metrics.csv",
        metric_rows,
        ["year", "model", "alpha", "predictions", "unique_athletes", "mae", "rmse", "mean_error"],
    )
    print(f"Audit and evaluation outputs written to {output_dir}")
    print(f"EMA alpha selected using 2025 predictions: {best_alpha}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--results", type=Path, required=True, help="Path to results.csv")
    parser.add_argument("--events", type=Path, required=True, help="Path to events.csv")
    parser.add_argument("--output-dir", type=Path, default=Path("outputs"))
    args = parser.parse_args()
    run(args.results, args.events, args.output_dir)


if __name__ == "__main__":
    main()
