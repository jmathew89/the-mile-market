# The Mile Market Pro

A research project on how recent race results should affect an estimate of a professional miler's next performance.

## Research question

How much weight should a runner's most recent race receive when estimating their next race-relative performance?

The project compares three estimates: the most recent result, the average of all earlier results, and an exponential moving average (EMA). The EMA update is:

$$
R_t = \alpha z_t + (1-\alpha)R_{t-1}
$$

Here, z_t is the runner's latest race-relative score, R_t is the updated estimate, and alpha controls how quickly the estimate reacts to new results.

## Dataset

The current dataset contains **389 performances across 24 men's and women's race fields**, from 12 meet editions between 2024 and 2026. It covers four recurring U.S. road-mile events:

- B.A.A. Invitational Mile
- The Guardian Mile
- USATF 1 Mile Road Championships / Grand Blue Mile
- New Balance 5th Avenue Mile, designated elite fields only

The starting audit identifies 228 runner IDs, 90 with at least two results and 43 with at least three. IDs are based mainly on normalized names, with a verified name variation merged when the full official birth date and country match. Of the 389 result rows, 274 include a full birth date, 10 include only a birth year, 105 have no birth-date value, and 302 include a country code. This is a practical matching system, not a universal athlete-ID database, so some unresolved spelling variations may still split the same runner into separate IDs.

The full event list, dates, official result URLs, and expected field sizes are in `data/raw/events.csv`. Collection rules are in `docs/data_collection.md`. The raw result table is stored as a compressed text file (`results.csv.gz.b64`) to keep the repository smaller. The analysis script reads it directly. It preserves each official mark, including suffixes, and stores numeric seconds separately.

## Main measurement

For each sex-specific race field, the score is:

$$
z_{ir} = \frac{\bar T_r - T_{ir}}{s_r}
$$

Here, T_ir is the runner's time, and T-bar_r and s_r are the mean and sample standard deviation of that race field. Positive scores mean faster than the field average. This adjusts for the overall pace of each race, but it does not remove differences in course difficulty, weather, tactics, or field strength.

The target is a later race-relative score, not an absolute pre-race time prediction.

## Initial evaluation

The current chronological test uses 2025 to select alpha and keeps 2026 as the later test year. Predictions are updated after each earlier race date, and results from the same date are not used to predict one another.

The 2025 tuning step selected alpha = 0.6 from a grid of 0.1 to 0.9. On the 2026 test set, the historical-average baseline performed best:

| Method | Predictions | MAE (z) | RMSE (z) |
|---|---:|---:|---:|
| Most recent result | 77 | 0.780 | 1.045 |
| Historical average | 77 | 0.704 | 0.896 |
| EMA, alpha = 0.6 | 77 | 0.727 | 0.937 |

The EMA did not beat the historical average on the 2026 test set. This is a useful result, not a failure to hide. It suggests that adding more weight to recent races did not improve predictions in this sample. The evaluation is still limited by the small number of events, repeated runners, and the way race-relative scores depend on each field.

Treat all numbers as an initial analysis until the source transcription and athlete matching receive another review.

## Reproduce

Requires Python 3.10 or newer. The analysis uses the Python standard library.

From this folder, run:

```bash
python -m unittest discover -s tests -v
python src/analyze.py --results data/raw/results.csv.gz.b64 --events data/raw/events.csv --output-dir outputs
```

The output files are `outputs/data_audit.md`, `outputs/alpha_tuning_2025.csv`, and `outputs/model_metrics.csv`. The analysis checks duplicate athletes and places, time consistency, field sizes, and consecutive placings against the event registry.

## Limits

This is a small observational sample of elite road-mile races, not all professional milers. Runners choose which meets to enter, event fields differ, and race-relative scores still depend on the field. Only four recurring meets are included. The model tests a narrow forecasting question and does not claim to measure financial-market behavior.
