#!/usr/bin/env python3
"""Leave-one-athlete-out validation for The Mile Market's relative-performance model.

This evaluates persistence in meet-relative z-scores. It does NOT forecast absolute
race times or estimate a race-winning probability. Hyperparameters are re-estimated
without the held-out athlete in each fold.
"""
from __future__ import annotations

import csv
import math
import statistics
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs" / "private"
Z90 = 1.6448536269514722


def read_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def write_rows(path: Path, rows: list[dict], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def fit_variances(training_groups: dict[tuple[str, str, str], list[dict]]) -> tuple[float, float, int]:
    """Match the pipeline's method-of-moments variance estimates on training athletes."""
    athlete_means: list[float] = []
    within_ss = 0.0
    within_df = 0
    inverse_history_lengths: list[float] = []

    for values in training_groups.values():
        z_values = [float(row["RelativeZ"]) for row in values]
        athlete_means.append(statistics.mean(z_values))
        inverse_history_lengths.append(1.0 / len(values))
        if len(z_values) >= 2:
            mean_z = statistics.mean(z_values)
            within_ss += sum((z - mean_z) ** 2 for z in z_values)
            within_df += len(z_values) - 1

    if within_df == 0 or len(athlete_means) < 2:
        raise ValueError("Insufficient repeated training histories for variance estimation")

    sigma2 = within_ss / within_df
    observed_mean_variance = statistics.variance(athlete_means)
    mean_measurement_variance = sigma2 * statistics.mean(inverse_history_lengths)
    tau2 = max(0.0, observed_mean_variance - mean_measurement_variance)
    return tau2, sigma2, within_df


def update_normal_prior(mean: float, variance: float, observation: float, observation_variance: float):
    denominator = variance + observation_variance
    gain = variance / denominator if denominator > 0 else 0.0
    updated_mean = mean + gain * (observation - mean)
    updated_variance = (1.0 - gain) * variance
    return updated_mean, updated_variance, gain


def evaluate(scores_path: Path, output_dir: Path = OUT) -> dict:
    rows = read_rows(scores_path)
    athlete_groups: dict[tuple[str, str, str], list[dict]] = defaultdict(list)
    for row in rows:
        if row["CompetitionLevel"] != "High School":
            continue
        key = (row["Sex"], row["Athlete"], row["Team"])
        athlete_groups[key].append(row)
    for values in athlete_groups.values():
        values.sort(key=lambda r: (r["Date"], r["Competition"]))

    repeated = {key: values for key, values in athlete_groups.items() if len(values) >= 2}
    predictions: list[dict] = []

    for held_key, held_values in sorted(repeated.items()):
        training = {key: values for key, values in athlete_groups.items() if key != held_key}
        tau2, sigma2, train_df = fit_variances(training)
        posterior_mean = 0.0
        posterior_variance = tau2
        history: list[float] = []

        for observation_number, target in enumerate(held_values, start=1):
            actual = float(target["RelativeZ"])
            if observation_number == 1:
                posterior_mean, posterior_variance, _ = update_normal_prior(
                    posterior_mean, posterior_variance, actual, sigma2
                )
                history.append(actual)
                continue

            predictive_sd = math.sqrt(max(0.0, posterior_variance + sigma2))
            prediction = posterior_mean
            previous = history[-1]
            historical_mean = statistics.mean(history)
            error = prediction - actual
            predictions.append({
                "Sex": held_key[0],
                "Athlete": held_key[1],
                "Team": held_key[2],
                "TargetDate": target["Date"],
                "TargetMeet": target["Competition"],
                "TargetObservationNumber": observation_number,
                "HistoryLength": len(history),
                "ActualRelativeZ": round(actual, 6),
                "BayesianPredictionZ": round(prediction, 6),
                "ZeroBaselinePredictionZ": 0.0,
                "PreviousScorePredictionZ": round(previous, 6),
                "HistoricalMeanPredictionZ": round(historical_mean, 6),
                "BayesianPredictiveSDZ": round(predictive_sd, 6),
                "Bayesian90LowerZ": round(prediction - Z90 * predictive_sd, 6),
                "Bayesian90UpperZ": round(prediction + Z90 * predictive_sd, 6),
                "Bayesian90IntervalCovered": int(abs(error) <= Z90 * predictive_sd),
                "TrainingAthletes": len(training),
                "TrainingRepeatedAthletes": sum(len(v) >= 2 for v in training.values()),
                "TrainingWithinAthleteDF": train_df,
                "TrainingObservationSDZ": round(math.sqrt(sigma2), 6),
                "TrainingBetweenAthleteSDZ": round(math.sqrt(tau2), 6),
            })

            # Update after evaluating this observation, so it can inform the next one.
            posterior_mean, posterior_variance, _ = update_normal_prior(
                posterior_mean, posterior_variance, actual, sigma2
            )
            history.append(actual)

    if not predictions:
        raise ValueError("No repeated high-school athlete histories available for validation")

    model_fields = [
        ("Bayesian shrinkage", "BayesianPredictionZ"),
        ("Meet-average baseline", "ZeroBaselinePredictionZ"),
        ("Previous-score baseline", "PreviousScorePredictionZ"),
        ("Historical-mean baseline", "HistoricalMeanPredictionZ"),
    ]
    metrics: list[dict] = []
    actual_values = [float(row["ActualRelativeZ"]) for row in predictions]
    for label, pred_field in model_fields:
        errors = [float(row[pred_field]) - float(row["ActualRelativeZ"]) for row in predictions]
        mae = statistics.mean(abs(error) for error in errors)
        rmse = math.sqrt(statistics.mean(error * error for error in errors))
        bias = statistics.mean(errors)
        metrics.append({
            "Model": label,
            "Predictions": len(errors),
            "MAE_Z": round(mae, 6),
            "RMSE_Z": round(rmse, 6),
            "MeanError_PredMinusActual_Z": round(bias, 6),
        })

    interval_coverage = statistics.mean(int(row["Bayesian90IntervalCovered"]) for row in predictions)
    average_predictive_sd = statistics.mean(float(row["BayesianPredictiveSDZ"]) for row in predictions)
    repeated_counts = CounterLike(len(v) for v in repeated.values())
    total_athletes = len(athlete_groups)
    single_count = sum(len(v) == 1 for v in athlete_groups.values())
    repeated_count = len(repeated)
    max_history = max(map(len, athlete_groups.values()))

    summary = [
        {"Metric": "High-school athlete identities", "Value": total_athletes},
        {"Metric": "Athletes with one performance", "Value": single_count},
        {"Metric": "Athletes with repeated performances", "Value": repeated_count},
        {"Metric": "Maximum performances per athlete", "Value": max_history},
        {"Metric": "Held-out subsequent observations", "Value": len(predictions)},
        {"Metric": "Bayesian 90% predictive interval coverage", "Value": round(interval_coverage, 6)},
        {"Metric": "Bayesian mean predictive SD (z units)", "Value": round(average_predictive_sd, 6)},
    ]

    prediction_fields = list(predictions[0].keys())
    write_rows(output_dir / "model_validation_predictions.csv", predictions, prediction_fields)
    write_rows(output_dir / "model_validation_metrics.csv", metrics, list(metrics[0].keys()))
    write_rows(output_dir / "model_validation_summary.csv", summary, ["Metric", "Value"])

    metric_map = {row["Model"]: row for row in metrics}
    bayes = metric_map["Bayesian shrinkage"]
    zero = metric_map["Meet-average baseline"]
    persistence = metric_map["Previous-score baseline"]
    historical = metric_map["Historical-mean baseline"]
    mae_improvement = (1 - float(bayes["MAE_Z"]) / float(zero["MAE_Z"])) * 100 if float(zero["MAE_Z"]) else 0.0

    report = f"""# Testing the model on later results

## Purpose

This test checks whether the Bayesian estimate does a better job than simple baselines at predicting an athlete's next **meet-relative z-score**. It does not predict absolute mile times, race-winning probabilities, or financial-market results.

## Validation design

- The unit held out is the athlete identity `(sex, athlete, team)`.
- For each of the {repeated_count} athletes with multiple results, all of that athlete's results are left out when estimating the model's variance parameters.
- The athlete's first result is used to start the estimate. Each later result is predicted using only that athlete's earlier relative scores.
- The test covers {len(predictions)} later results from {repeated_count} athletes.
- The comparisons are a prediction of zero (the event average), the athlete's previous score, and the athlete's average of earlier scores.
- The 90% prediction interval uses the variance estimates from the training data and a normal-distribution approximation.

## Results

| Model | Predictions | MAE (z) | RMSE (z) | Mean error (z) |
|---|---:|---:|---:|---:|
| Bayesian shrinkage | {bayes['Predictions']} | {float(bayes['MAE_Z']):.3f} | {float(bayes['RMSE_Z']):.3f} | {float(bayes['MeanError_PredMinusActual_Z']):+.3f} |
| Event-mean baseline (z = 0) | {zero['Predictions']} | {float(zero['MAE_Z']):.3f} | {float(zero['RMSE_Z']):.3f} | {float(zero['MeanError_PredMinusActual_Z']):+.3f} |
| Previous-score baseline | {persistence['Predictions']} | {float(persistence['MAE_Z']):.3f} | {float(persistence['RMSE_Z']):.3f} | {float(persistence['MeanError_PredMinusActual_Z']):+.3f} |
| Historical-mean baseline | {historical['Predictions']} | {float(historical['MAE_Z']):.3f} | {float(historical['RMSE_Z']):.3f} | {float(historical['MeanError_PredMinusActual_Z']):+.3f} |

The Bayesian model's MAE is {mae_improvement:.1f}% lower than the event-average baseline, but its RMSE is {float(bayes['RMSE_Z']) - float(zero['RMSE_Z']):.3f} z units higher. Its 90% prediction intervals include {int(round(interval_coverage * len(predictions)))} of the {len(predictions)} later results ({interval_coverage:.1%}).

## Interpretation

The results are **mixed**. Shrinkage slightly lowers the average absolute error compared with predicting the event average, and it does better than simply using the previous score. However, the event-average baseline has a lower RMSE, which means the Bayesian model makes some larger errors. The historical-average baseline is also competitive.

The sample is small: {len(predictions)} later results from {repeated_count} athletes. Some athletes contribute more than one result, so the observations are not independent. The variance values are also simple method-of-moments estimates. The model does not fully account for uncertainty in those values.

## What is being predicted

The test uses a z-score calculated from the athlete's actual race field. It shows how the athlete performed compared with the other runners in that race. Since the future field's average and standard deviation are not known before the race, this is a test of whether relative performance carries over to later meets. It is not a pre-race prediction of an absolute finishing time.

## Conclusion

The model is a useful starting point for combining noisy relative-performance results, but this test does not show that it predicts better than the simpler methods. Bayesian shrinkage can help stabilize estimates, but more athletes with repeated results and a test on new races collected later would be needed before claiming reliable predictions.
"""
    (output_dir / "model_validation_report.md").write_text(report, encoding="utf-8")

    return {
        "repeated_athletes": repeated_count,
        "held_out_predictions": len(predictions),
        "bayesian_mae_z": float(bayes["MAE_Z"]),
        "zero_baseline_mae_z": float(zero["MAE_Z"]),
        "bayesian_rmse_z": float(bayes["RMSE_Z"]),
        "zero_baseline_rmse_z": float(zero["RMSE_Z"]),
        "bayesian_90_interval_coverage": interval_coverage,
    }


class CounterLike(dict):
    def __init__(self, values):
        counts = defaultdict(int)
        for value in values:
            counts[value] += 1
        super().__init__(counts)


if __name__ == "__main__":
    result = evaluate(OUT / "relative_performance_scores.csv")
    print("Model evaluation completed.")
    for key, value in result.items():
        print(f"{key}: {value}")
