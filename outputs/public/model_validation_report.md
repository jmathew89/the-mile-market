# Preliminary out-of-sample evaluation

## Purpose

This evaluation tests whether the athlete-level Bayesian shrinkage estimate predicts a held-out athlete's next **meet-relative z-score** better than simple baselines. It does not test absolute mile-time forecasting, race-winning probabilities, or financial-market performance.

## Validation design

- The unit held out is the athlete identity `(sex, athlete, team)`.
- For each of the 15 athletes with repeated results, all of that athlete's rows are excluded when estimating the population variance parameters.
- The athlete's first result initializes their individual posterior; each later result is predicted using only that athlete's earlier relative scores.
- There are 18 held-out subsequent observations from 15 athletes.
- Benchmarks are a prediction of zero (the event-field mean), the previous relative score, and the athlete's historical mean.
- The 90% predictive interval uses the plug-in training-fold variances and a normal predictive approximation.

## Results

| Model | Predictions | MAE (z) | RMSE (z) | Mean error (z) |
|---|---:|---:|---:|---:|
| Bayesian shrinkage | 18 | 0.824 | 1.077 | +0.138 |
| Event-mean baseline (z = 0) | 18 | 0.836 | 1.031 | +0.014 |
| Previous-score baseline | 18 | 0.915 | 1.231 | +0.579 |
| Historical-mean baseline | 18 | 0.892 | 1.206 | +0.556 |

The Bayesian model's MAE is 1.4% lower than the event-mean baseline, but its RMSE is +0.047 z units relative to that baseline. Its 90% predictive interval covers 16/18 held-out observations (88.9%).

## Interpretation

The results are **mixed**, not a decisive model win. Shrinkage slightly improves average absolute error compared with predicting the field average, and it performs better than carrying forward the previous score. However, the event-mean baseline has lower RMSE, meaning the Bayesian model makes larger errors on some observations. The historical-mean baseline is also competitive.

The sample is very small: 18 subsequent observations from 15 athletes. Several athletes contribute more than one target result, so the 18 observations are not independent. The variance estimates are also method-of-moments plug-in estimates, not a full Bayesian posterior over all model parameters.

## Important target definition

The outcome being evaluated is a z-score calculated from the athlete's actual meet field. It describes how the athlete performed relative to that field after the event. Since the future field's mean and standard deviation are not known before the race, this is a retrospective test of **relative-performance persistence**, not a pre-race forecast of an absolute finishing time.

## Conclusion

The current model is useful as an exploratory framework for combining noisy relative-performance observations, but this validation does not establish strong predictive superiority. The defensible conclusion is that Bayesian shrinkage is a reasonable way to stabilize estimates, while further repeated athlete histories and genuinely forward-in-time validation would be needed before claiming reliable predictive performance.
