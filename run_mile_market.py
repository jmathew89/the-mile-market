#!/usr/bin/env python3
"""Run The Mile Market's integrated data and fair-estimate pipeline.

Usage:
    python run_mile_market.py
    python run_mile_market.py --workbook data/private/high_school_2026.xlsx

The pipeline keeps high-school, collegiate indoor, and elite/open road-mile
contexts separate. It calculates meet-relative scores for each event context,
then fits the exploratory Bayesian shrinkage model to the high-school data only.
"""
from __future__ import annotations

import argparse
import csv
import math
import statistics
from collections import defaultdict
from datetime import date, datetime
from pathlib import Path
from typing import Iterable

try:
    from openpyxl import load_workbook
except ImportError as exc:  # pragma: no cover
    raise SystemExit("Missing dependency: install openpyxl with `pip install openpyxl`.") from exc

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "data" / "raw"
OUT = ROOT / "outputs" / "private"

FIELDS = [
    "Sex", "Athlete", "Team", "Country", "ClassYear", "Competition",
    "Date", "Event", "Time", "TimeSec", "Place", "Venue", "VenueType",
    "CompetitionLevel", "Season", "SourceName", "SourceURL", "ResultStatus",
    "TimingQualifier", "OriginalSheet",
]
Z90 = 1.6448536269514722


def clean_text(value: object) -> str:
    if value is None:
        return ""
    return " ".join(str(value).replace("\r", " ").replace("\n", " ").split())


def parse_time_seconds(value: object) -> tuple[float, str]:
    """Convert M:SS[.fraction] to seconds; retain trailing source qualifier."""
    raw = clean_text(value)
    if not raw:
        raise ValueError("Missing performance time")
    qualifier = ""
    while raw and raw[-1].isalpha():
        qualifier = raw[-1] + qualifier
        raw = raw[:-1]
    parts = raw.split(":")
    if len(parts) != 2:
        raise ValueError(f"Unsupported mile time format: {value!r}")
    minutes = int(parts[0])
    seconds = float(parts[1])
    if minutes < 0 or not (0 <= seconds < 60):
        raise ValueError(f"Invalid mile time: {value!r}")
    return minutes * 60 + seconds, qualifier


def as_date(value: object) -> str:
    if isinstance(value, datetime):
        return value.date().isoformat()
    if isinstance(value, date):
        return value.isoformat()
    text = clean_text(value)
    if not text:
        return ""
    return text[:10]


def load_high_school_workbook(path: Path) -> list[dict]:
    """Read the user's workbook: first tab is boys, second tab is girls."""
    workbook = load_workbook(path, data_only=True, read_only=True)
    if len(workbook.worksheets) < 2:
        raise ValueError("High-school workbook must contain two sheets: boys first, girls second.")
    records: list[dict] = []
    sheet_sex = {0: "Men", 1: "Women"}
    for sheet_index, ws in enumerate(workbook.worksheets[:2]):
        sex = sheet_sex[sheet_index]
        values = ws.iter_rows(values_only=True)
        try:
            headers = [clean_text(x) for x in next(values)]
        except StopIteration:
            raise ValueError(f"Empty worksheet: {ws.title}")
        header_map = {name: i for i, name in enumerate(headers) if name}
        required = {"Athlete", "School", "Meet", "Date", "Event", "Time", "Season"}
        missing = required - set(header_map)
        if missing:
            raise ValueError(f"Worksheet {ws.title} is missing columns: {sorted(missing)}")
        for row_number, values_row in enumerate(values, start=2):
            if not values_row or all(x is None for x in values_row):
                continue
            row = {name: values_row[idx] if idx < len(values_row) else None for name, idx in header_map.items()}
            athlete = clean_text(row.get("Athlete"))
            if not athlete:
                continue
            event = clean_text(row.get("Event"))
            if event.casefold() not in {"1 mile", "mile"}:
                raise ValueError(f"Unexpected event {event!r} on {ws.title} row {row_number}")
            time_text = clean_text(row.get("Time"))
            time_sec, qualifier = parse_time_seconds(time_text)
            supplied_sec = row.get("Time (sec)")
            if supplied_sec not in (None, "") and abs(float(supplied_sec) - time_sec) > 0.03:
                raise ValueError(
                    f"Time mismatch on {ws.title} row {row_number}: "
                    f"{time_text} != {supplied_sec} seconds"
                )
            season = clean_text(row.get("Season"))
            records.append({
                "Sex": sex,
                "Athlete": athlete,
                "Team": clean_text(row.get("School")),
                "Country": "",
                "ClassYear": "",
                "Competition": clean_text(row.get("Meet")),
                "Date": as_date(row.get("Date")),
                "Event": "1 Mile",
                "Time": time_text,
                "TimeSec": round(time_sec, 3),
                "Place": "",
                "Venue": "",
                "VenueType": "Outdoor Track",
                "CompetitionLevel": "High School",
                "Season": f"{season} 2026" if season and "2026" not in season else season,
                "SourceName": "Athletic.net (manually collected)",
                "SourceURL": "",
                "ResultStatus": "Not recorded in workbook",
                "TimingQualifier": qualifier,
                "OriginalSheet": ws.title,
            })
    return records


def load_supplemental_csv(path: Path) -> list[dict]:
    rows: list[dict] = []
    with path.open("r", newline="", encoding="utf-8-sig") as f:
        for line_number, raw in enumerate(csv.DictReader(f), start=2):
            time_sec, parsed_qualifier = parse_time_seconds(raw.get("Time", ""))
            qualifier = clean_text(raw.get("TimingQualifier")) or parsed_qualifier
            row = {key: clean_text(value) for key, value in raw.items()}
            row.update({
                "TimeSec": round(time_sec, 3),
                "Date": as_date(row.get("Date")),
                "Place": int(row["Place"]) if row.get("Place") else "",
                "OriginalSheet": "",
            })
            if not row.get("Athlete") or not row.get("Competition") or not row.get("Date"):
                raise ValueError(f"Missing identity/date fields in {path.name} row {line_number}")
            rows.append(row)
    return rows


def write_csv(path: Path, rows: list[dict], fields: list[str] | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if fields is None:
        fields = FIELDS if not rows else list(rows[0].keys())
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def cdf_standard_normal(x: float) -> float:
    return 0.5 * (1.0 + math.erf(x / math.sqrt(2.0)))


def event_context_analysis(rows: list[dict]) -> tuple[list[dict], list[dict]]:
    groups: dict[tuple, list[dict]] = defaultdict(list)
    for row in rows:
        key = (row["Sex"], row["CompetitionLevel"], row["VenueType"], row["Competition"], row["Date"])
        groups[key].append(row)
    summary: list[dict] = []
    scored: list[dict] = []
    for key, members in sorted(groups.items()):
        times = [float(x["TimeSec"]) for x in members]
        mean = statistics.mean(times)
        sd = statistics.stdev(times) if len(times) > 1 else 0.0
        sex, level, venue_type, competition, event_date = key
        summary.append({
            "Sex": sex, "CompetitionLevel": level, "VenueType": venue_type,
            "Competition": competition, "Date": event_date, "N": len(members),
            "MeanTimeSec": round(mean, 3), "SDTimeSec": round(sd, 3),
            "FastestTimeSec": round(min(times), 3), "SlowestTimeSec": round(max(times), 3),
        })
        for member in members:
            z = (mean - float(member["TimeSec"])) / sd if sd > 0 else 0.0
            scored.append({**member, "ContextN": len(members), "ContextMeanSec": round(mean, 3),
                           "ContextSDSec": round(sd, 3), "RelativeZ": round(z, 6)})
    return summary, scored


def high_school_bayesian_estimates(scored_rows: list[dict]) -> tuple[list[dict], list[dict], dict]:
    """Exploratory Normal-Normal shrinkage model, fit to high-school data only."""
    hs = [r for r in scored_rows if r["CompetitionLevel"] == "High School"]
    athlete_groups: dict[tuple, list[dict]] = defaultdict(list)
    for row in hs:
        key = (row["Sex"], row["Athlete"], row["Team"])
        athlete_groups[key].append(row)
    repeated = {k: sorted(v, key=lambda r: (r["Date"], r["Competition"]))
                for k, v in athlete_groups.items() if len(v) >= 2}
    within_ss = 0.0
    within_df = 0
    means: dict[tuple, float] = {}
    for key, values in athlete_groups.items():
        zs = [float(r["RelativeZ"]) for r in values]
        means[key] = statistics.mean(zs)
    for values in repeated.values():
        zs = [float(r["RelativeZ"]) for r in values]
        within_ss += sum((z - statistics.mean(zs)) ** 2 for z in zs)
        within_df += len(zs) - 1
    if within_df == 0:
        raise ValueError("Need repeated high-school athlete histories to estimate observation variance.")
    sigma2 = within_ss / within_df
    obs_mean_var = statistics.variance(list(means.values())) if len(means) > 1 else 0.0
    mean_inv_n = statistics.mean([1.0 / len(v) for v in athlete_groups.values()])
    tau2_raw = obs_mean_var - sigma2 * mean_inv_n
    tau2 = max(0.0, tau2_raw)

    estimates: list[dict] = []
    updates: list[dict] = []
    for key, values in sorted(athlete_groups.items()):
        values = sorted(values, key=lambda r: (r["Date"], r["Competition"]))
        current_mean = 0.0
        current_var = tau2
        zs = [float(r["RelativeZ"]) for r in values]
        for index, obs in enumerate(values, start=1):
            prior_mean = current_mean
            prior_var = current_var
            denom = prior_var + sigma2
            gain = prior_var / denom if denom > 0 else 0.0
            current_mean = prior_mean + gain * (float(obs["RelativeZ"]) - prior_mean)
            current_var = (1.0 - gain) * prior_var
            updates.append({
                "Sex": key[0], "Athlete": key[1], "Team": key[2],
                "ObservationNumber": index, "Date": obs["Date"], "Competition": obs["Competition"],
                "Time": obs["Time"], "ObservedRelativeZ": round(float(obs["RelativeZ"]), 6),
                "PriorEstimateZ": round(prior_mean, 6), "UpdateWeight": round(gain, 6),
                "PosteriorEstimateZ": round(current_mean, 6),
                "PosteriorSDZ": round(math.sqrt(current_var), 6),
            })
        posterior_sd = math.sqrt(current_var)
        p_above = cdf_standard_normal(current_mean / posterior_sd) if posterior_sd > 0 else 0.5
        estimates.append({
            "Sex": key[0], "Athlete": key[1], "Team": key[2],
            "NPerformances": len(values), "FirstDate": values[0]["Date"], "LastDate": values[-1]["Date"],
            "MeanObservedRelativeZ": round(statistics.mean(zs), 6),
            "LastObservedRelativeZ": round(zs[-1], 6),
            "BayesianEstimateZ": round(current_mean, 6), "PosteriorSDZ": round(posterior_sd, 6),
            "Credible90LowerZ": round(current_mean - Z90 * posterior_sd, 6),
            "Credible90UpperZ": round(current_mean + Z90 * posterior_sd, 6),
            "ProbabilityLatentRelativePerformanceAboveZero": round(p_above, 6),
            "HistoryStatus": "Repeated" if len(values) >= 2 else "Single observation",
        })
    params = {
        "HighSchoolObservationSD_Z": math.sqrt(sigma2),
        "HighSchoolBetweenAthleteSD_Z": math.sqrt(tau2),
        "WithinAthleteDegreesFreedom": within_df,
        "UnconstrainedBetweenAthleteVariance": tau2_raw,
        "Athletes": len(athlete_groups),
        "RepeatedAthletes": len(repeated),
    }
    return estimates, updates, params


def make_outputs(rows: list[dict], summary: list[dict], scored: list[dict],
                 estimates: list[dict], updates: list[dict], params: dict,
                 output_dir: Path = OUT) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    write_csv(output_dir / "combined_performances.csv", rows, FIELDS)
    write_csv(output_dir / "event_context_summary.csv", summary)
    score_fields = FIELDS + ["ContextN", "ContextMeanSec", "ContextSDSec", "RelativeZ"]
    write_csv(output_dir / "relative_performance_scores.csv", scored, score_fields)
    write_csv(output_dir / "high_school_fair_estimates.csv", estimates)
    write_csv(output_dir / "high_school_update_history.csv", updates)
    write_csv(output_dir / "model_parameters.csv", [{"Parameter": k, "Value": round(v, 6) if isinstance(v, float) else v}
                                               for k, v in params.items()])

    duplicates = defaultdict(int)
    for r in rows:
        k = (r["Sex"], r["Athlete"].casefold(), r["Competition"].casefold(), r["Date"], r["Time"])
        duplicates[k] += 1
    duplicate_n = sum(1 for n in duplicates.values() if n > 1)
    by_level: dict[str, list[dict]] = defaultdict(list)
    for row in rows:
        by_level[row["CompetitionLevel"]].append(row)
    lines = [
        "# Integrated Mile Market data audit", "",
        f"Total performance rows: **{len(rows)}**", "",
        "## Count by competition level", "",
        "| Level | Performances | Athletes (within level) | Events |", "|---|---:|---:|---:|",
    ]
    for level, members in sorted(by_level.items()):
        athletes = {(r["Sex"], r["Athlete"], r["Team"]) for r in members}
        events = {(r["Sex"], r["Competition"], r["Date"]) for r in members}
        lines.append(f"| {level} | {len(members)} | {len(athletes)} | {len(events)} |")
    lines += [
        "", f"Exact duplicate performance keys: **{duplicate_n}**", "",
        "## Important comparison limits", "",
        "- High-school observations are outdoor track miles.",
        "- The NCAA sample is the men's and women's Division I indoor mile finals on a banked 200m track.",
        "- The elite/open sample is the New Balance 5th Avenue road mile.",
        "- Raw finishing times across these three settings should not be treated as directly comparable.",
        "- Relative z-scores are calculated within each sex-specific event field. They are descriptive and do not remove all selection or venue effects.",
        "- The Bayesian fair-estimate model is fitted to high-school data only. The collegiate and road-mile samples are currently comparison datasets, not model-training data.",
        "- The current real-data model remains exploratory; it is not a validated future-performance forecasting system.",
        "",
    ]
    (output_dir / "data_audit.md").write_text("\n".join(lines), encoding="utf-8")

    # concise descriptive level summary (means are reported with a warning in docs)
    comparison_rows = []
    for key, members in sorted(by_level.items()):
        for sex in ("Men", "Women"):
            group = [r for r in members if r["Sex"] == sex]
            if not group:
                continue
            times = [float(r["TimeSec"]) for r in group]
            comparison_rows.append({
                "CompetitionLevel": key, "Sex": sex, "N": len(group),
                "MeanTimeSec": round(statistics.mean(times), 3),
                "MedianTimeSec": round(statistics.median(times), 3),
                "FastestTimeSec": round(min(times), 3), "SlowestTimeSec": round(max(times), 3),
            })
    write_csv(output_dir / "level_descriptive_summary.csv", comparison_rows)


def run(workbook: Path,
        college_csv: Path = RAW / "college_ncaadi_indoor_2026.csv",
        elite_csv: Path = RAW / "elite_open_road_mile_2026.csv",
        output_dir: Path = OUT) -> dict:
    """Run the analysis from a locally held high-school workbook and sourced comparison CSVs.

    The workbook contains identifiable school-age athlete records. Keep it local and
    write row-level outputs to an ignored directory rather than committing them.
    """
    hs = load_high_school_workbook(workbook)
    college = load_supplemental_csv(college_csv)
    elite = load_supplemental_csv(elite_csv)
    rows = hs + college + elite
    # Validate required fields and consistent event/date/time representation.
    for i, row in enumerate(rows, start=1):
        for field in ("Sex", "Athlete", "Competition", "Date", "Event", "Time", "CompetitionLevel", "VenueType"):
            if not clean_text(row.get(field)):
                raise ValueError(f"Missing {field} in combined row {i}")
        if row["Sex"] not in {"Men", "Women"}:
            raise ValueError(f"Unexpected sex value in row {i}: {row['Sex']}")
        row["TimeSec"] = float(row["TimeSec"])
    summary, scored = event_context_analysis(rows)
    estimates, updates, params = high_school_bayesian_estimates(scored)
    make_outputs(rows, summary, scored, estimates, updates, params, output_dir)
    # Run the held-out athlete validation after rebuilding the model inputs.
    from evaluate_model import evaluate as evaluate_model
    validation = evaluate_model(output_dir / "relative_performance_scores.csv", output_dir)
    return {
        "rows": len(rows), "high_school": len(hs), "collegiate": len(college), "elite_open": len(elite),
        "contexts": len(summary), "athletes": len({(r['Sex'], r['CompetitionLevel'], r['Athlete'], r['Team']) for r in rows}),
        "repeated_hs_athletes": params["RepeatedAthletes"], "model_parameters": params,
        "model_validation": validation,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Run The Mile Market integrated analysis")
    parser.add_argument(
        "--workbook", type=Path, default=ROOT / "data" / "private" / "high_school_2026.xlsx",
        help="Locally held two-sheet workbook; first worksheet boys, second worksheet girls",
    )
    parser.add_argument("--college-csv", type=Path, default=RAW / "college_ncaadi_indoor_2026.csv",
                        help="Sourced NCAA indoor comparison results")
    parser.add_argument("--elite-csv", type=Path, default=RAW / "elite_open_road_mile_2026.csv",
                        help="Sourced 5th Avenue road-mile comparison results")
    parser.add_argument("--output-dir", type=Path, default=OUT,
                        help="Local output directory (default is ignored by Git)")
    args = parser.parse_args()
    if not args.workbook.is_file():
        parser.error(
            f"High-school workbook not found: {args.workbook}. "
            "Place your private workbook there or pass --workbook with its local path. "
            "The workbook is intentionally not included in the public repository."
        )
    result = run(args.workbook, args.college_csv, args.elite_csv, args.output_dir)
    print("The Mile Market pipeline completed.")
    for key, value in result.items():
        print(f"{key}: {value}")
    print(f"Outputs written to: {args.output_dir}")


if __name__ == "__main__":
    main()
