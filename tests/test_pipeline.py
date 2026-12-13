import csv
import tempfile
import unittest
from pathlib import Path

from openpyxl import Workbook

from run_mile_market import FIELDS, load_high_school_workbook, load_supplemental_csv, parse_time_seconds, run
from build_public_outputs import PUBLIC_FILES, build_public_outputs


class PipelineTests(unittest.TestCase):
    def test_time_parser(self):
        self.assertAlmostEqual(parse_time_seconds("5:07.2")[0], 307.2)
        self.assertAlmostEqual(parse_time_seconds("3:45.0h")[0], 225.0)
        self.assertEqual(parse_time_seconds("3:45.0h")[1], "h")
        self.assertAlmostEqual(parse_time_seconds("4:40.06")[0], 280.06)

    def test_published_comparison_sources(self):
        root = Path(__file__).resolve().parents[1]
        college = load_supplemental_csv(root / "data/raw/college_ncaadi_indoor_2026.csv")
        elite = load_supplemental_csv(root / "data/raw/elite_open_road_mile_2026.csv")
        self.assertEqual(len(college), 20)
        self.assertEqual(len(elite), 50)

    def _make_workbook(self, path: Path):
        workbook = Workbook()
        boys = workbook.active
        boys.title = "Boys"
        headers = ["Athlete", "School", "Meet", "Date", "Event", "Time", "Season", "Time (sec)"]
        boys.append(headers)
        meet_a = ["Meet A", "2026-04-15", ["4:50.0", "4:55.0", "5:00.0", "5:05.0"]]
        meet_b = ["Meet B", "2026-04-22", ["4:49.0", "4:56.0", "5:01.0", "5:04.0"]]
        for meet, date, times in [meet_a, meet_b]:
            for i, time in enumerate(times, start=1):
                seconds = parse_time_seconds(time)[0]
                boys.append([f"Runner {i}", "School A", meet, date, "1 Mile", time, "Outdoor", seconds])

        girls = workbook.create_sheet("Girls")
        girls.append(headers)
        for i, time in enumerate(["5:40.0", "5:50.0", "6:00.0", "6:10.0"], start=1):
            girls.append([f"Runner W{i}", "School B", "Meet C", "2026-04-22", "1 Mile", time,
                          "Outdoor", parse_time_seconds(time)[0]])
        workbook.save(path)

    def test_local_workbook_parser(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "input.xlsx"
            self._make_workbook(path)
            rows = load_high_school_workbook(path)
            self.assertEqual(len(rows), 12)
            self.assertEqual(sum(row["Sex"] == "Men" for row in rows), 8)
            self.assertEqual(sum(row["Sex"] == "Women" for row in rows), 4)

    def test_public_output_builder_uses_aggregate_allowlist(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            private_dir = tmp_path / "private"
            public_dir = tmp_path / "public"
            private_dir.mkdir()
            public_dir.mkdir()

            (public_dir / "README.md").write_text("Public output index\\n", encoding="utf-8")
            (public_dir / "combined_performances.csv").write_text(
                "Athlete,School\\nPrivate Runner,Private School\\n", encoding="utf-8"
            )
            stale_dir = public_dir / "stale_private_folder"
            stale_dir.mkdir()
            (stale_dir / "private.csv").write_text("private\\n", encoding="utf-8")

            for name in PUBLIC_FILES:
                if name in {"event_context_summary.csv", "level_descriptive_summary.csv"}:
                    (private_dir / name).write_text(
                        "CompetitionLevel,FastestTimeSec,SlowestTimeSec\\n"
                        "High School,270.89,445.76\\n"
                        "Collegiate,238.94,241.32\\n",
                        encoding="utf-8",
                    )
                else:
                    (private_dir / name).write_text("aggregate\\n", encoding="utf-8")

            (private_dir / "combined_performances.csv").write_text(
                "Athlete,School\\nPrivate Runner,Private School\\n", encoding="utf-8"
            )
            (private_dir / "high_school_fair_estimates.csv").write_text(
                "Athlete,BayesianEstimateZ\\nPrivate Runner,0.5\\n", encoding="utf-8"
            )

            copied = build_public_outputs(private_dir, public_dir)
            self.assertEqual(set(copied), set(PUBLIC_FILES))
            self.assertEqual(
                {p.name for p in public_dir.iterdir()},
                set(PUBLIC_FILES) | {"README.md"},
            )
            self.assertTrue((public_dir / "README.md").is_file())
            self.assertFalse((public_dir / "combined_performances.csv").exists())
            self.assertFalse((public_dir / "stale_private_folder").exists())
            self.assertFalse((public_dir / "high_school_fair_estimates.csv").exists())

            for name in ("event_context_summary.csv", "level_descriptive_summary.csv"):
                with (public_dir / name).open(newline="", encoding="utf-8") as f:
                    rows = list(csv.DictReader(f))
                high_school = next(row for row in rows if row["CompetitionLevel"] == "High School")
                collegiate = next(row for row in rows if row["CompetitionLevel"] == "Collegiate")
                self.assertEqual(high_school["FastestTimeSec"], "")
                self.assertEqual(high_school["SlowestTimeSec"], "")
                self.assertEqual(collegiate["FastestTimeSec"], "238.94")
                self.assertEqual(collegiate["SlowestTimeSec"], "241.32")

    def test_pipeline_writes_local_outputs(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            workbook = tmp_path / "input.xlsx"
            self._make_workbook(workbook)
            college = tmp_path / "college.csv"
            elite = tmp_path / "elite.csv"
            for path in (college, elite):
                with path.open("w", newline="", encoding="utf-8") as f:
                    writer = csv.DictWriter(f, fieldnames=FIELDS)
                    writer.writeheader()
            out = tmp_path / "outputs"
            result = run(workbook, college, elite, out)
            self.assertEqual(result["high_school"], 12)
            self.assertEqual(result["repeated_hs_athletes"], 4)
            self.assertEqual(result["model_validation"]["held_out_predictions"], 4)
            self.assertTrue((out / "model_validation_metrics.csv").is_file())
            self.assertTrue((out / "model_validation_report.md").is_file())


if __name__ == "__main__":
    unittest.main()
