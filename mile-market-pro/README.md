# The Mile Market Pro

A small research project on how recent race results should affect an estimate of a professional miler's current performance.

## Research question

How much weight should a runner's most recent race receive when estimating their next race-relative performance?

The project compares three estimates: the most recent result, the average of all earlier results, and an exponential moving average (EMA). The EMA update is:

$$
R_t = \alpha z_t + (1-\alpha)R_{t-1}
$$

Here, z_t is the runner's latest race-relative score, R_t is the updated estimate, and alpha controls how quickly the estimate reacts to new results.

## Data scope

The starting source list covers elite or professional road-mile fields at four recurring events from 2024 through 2026: the B.A.A. Invitational Mile, Guardian Mile, USATF 1 Mile Road Championships, and New Balance 5th Avenue Mile.

Only the designated elite or championship mile field is eligible. Open, mass-participation, track-mile, and non-mile results are excluded. Official result pages are listed in data/raw/events.csv.

The raw results file is not considered complete until every selected field has been transcribed and checked against its official results page. No sample counts or model results are reported yet.

## Main measurement

For each sex-specific race field, the main score will be a time-based z-score:

$$
z_{ir} = \frac{\bar T_r - T_{ir}}{s_r}
$$

Here, T_ir is the runner's time, and T-bar_r and s_r are the mean and sample standard deviation of that race field. Positive scores mean faster than the field average. This adjusts for the overall pace of each race, but it does not remove differences in course difficulty, weather, tactics, or field strength.

The target is a later race-relative score, not an absolute pre-race time prediction.

## Evaluation plan

- Keep every prediction chronological. A result can only use races that happened earlier.
- Use 2024 results to establish histories.
- Choose alpha using 2025 predictions only.
- Evaluate the selected alpha on 2026 predictions.
- Compare EMA with the most-recent-result and historical-average baselines.
- Report the number of predictions, MAE, and RMSE. If the EMA does not outperform the baselines, report that result plainly.

The model will use one shared alpha across the combined standardized scores, rather than fitting separate values to small groups.

## Reproduce

Requires Python 3.10 or newer. The analysis uses the Python standard library.

Run tests from this folder with: python -m unittest discover -s tests -v

Run the analysis after data/raw/results.csv has been fully collected with: python src/analyze.py --results data/raw/results.csv --events data/raw/events.csv --output-dir outputs

The blank data schema is in data/templates/results_template.csv.

## Important limits

This is a small observational sample of elite road-mile races, not all professional milers. Runners choose which meets to enter, event fields differ, and race-relative scores still depend on the field. Results across years do not form a controlled experiment. The project tests a narrow forecasting question and does not claim to measure financial-market behavior.
