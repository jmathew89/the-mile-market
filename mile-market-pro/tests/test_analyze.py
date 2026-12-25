import csv
import tempfile
import unittest
from pathlib import Path

from src.analyze import add_race_relative_scores, load_and_validate, parse_time_text, predict_year


class AnalyzeTests(unittest.TestCase):
    def test_parse_time_text(self):
        self.assertAlmostEqual(parse_time_text("3:55.8h"), 235.8)
        self.assertAlmostEqual(parse_time_text("4:12.03"), 252.03)

    def test_scores_are_positive_for_faster_than_field_average(self):
        rows = [
            {"event_id": "A", "sex": "M", "athlete_id": "a", "time_seconds": 240.0},
            {"event_id": "A", "sex": "M", "athlete_id": "b", "time_seconds": 242.0},
            {"event_id": "A", "sex": "M", "athlete_id": "c", "time_seconds": 244.0},
        ]
        scored = add_race_relative_scores(rows)
        self.assertGreater(scored[0]["z_score"], 0)
        self.assertAlmostEqual(scored[1]["z_score"], 0)
        self.assertLess(scored[2]["z_score"], 0)

    def test_walk_forward_uses_only_earlier_results(self):
        rows = [
            {"event_id": "A", "sex": "M", "athlete_id": "runner", "year": 2024,
             "event_date": "2024-01-01", "place": 1, "z_score": 1.0},
            {"event_id": "B", "sex": "M", "athlete_id": "runner", "year": 2025,
             "event_date": "2025-01-01", "place": 1, "z_score": 0.0},
            {"event_id": "C", "sex": "M", "athlete_id": "runner", "year": 2025,
             "event_date": "2025-02-01", "place": 1, "z_score": -1.0},
        ]
        predictions = predict_year(rows, 2025, 0.5)
        self.assertEqual(predictions["last_result"]["predicted"], [1.0, 0.0])
        self.assertEqual(predictions["ema"]["predicted"], [1.0, 0.5])

    def test_expected_field_size_mismatch_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            events_path = root / "events.csv"
            results_path = root / "results.csv"
            with events_path.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(
                    handle,
                    fieldnames=["event_id", "event_date", "year", "expected_men_finishers", "expected_women_finishers"],
                )
                writer.writeheader()
                writer.writerow({
                    "event_id": "A", "event_date": "2024-01-01", "year": "2024",
                    "expected_men_finishers": "3", "expected_women_finishers": "0",
                })
            fields = ["event_id", "sex", "place", "athlete_name", "athlete_id", "mark_text", "time_seconds"]
            with results_path.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=fields)
                writer.writeheader()
                for place in (1, 2):
                    writer.writerow({
                        "event_id": "A", "sex": "M", "place": place,
                        "athlete_name": f"Runner {place}", "athlete_id": f"runner {place}",
                        "mark_text": "4:00.0", "time_seconds": "240.0",
                    })
            with self.assertRaisesRegex(ValueError, "expected 3"):
                load_and_validate(events_path, results_path)

    def test_duplicate_athlete_in_event_is_rejected(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            root = Path(temp_dir)
            events_path = root / "events.csv"
            results_path = root / "results.csv"
            with events_path.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(writer_handle := handle, fieldnames=["event_id", "event_date", "year"])
                writer.writeheader()
                writer.writerow({"event_id": "A", "event_date": "2024-01-01", "year": "2024"})
            fields = ["event_id", "sex", "place", "athlete_name", "athlete_id", "country", "mark_text", "time_seconds"]
            with results_path.open("w", newline="", encoding="utf-8") as handle:
                writer = csv.DictWriter(handle, fieldnames=fields)
                writer.writeheader()
                for place in (1, 2):
                    writer.writerow({"event_id": "A", "sex": "M", "place": place,
                                     "athlete_name": "Runner", "athlete_id": "runner", "country": "USA",
                                     "mark_text": "4:00.0", "time_seconds": "240.0"})
            with self.assertRaisesRegex(ValueError, "Duplicate athlete"):
                load_and_validate(events_path, results_path)


if __name__ == "__main__":
    unittest.main()
