# Testing the model on later results

## Purpose

This test checks whether the Bayesian estimate does a better job than simple baselines at predicting an athlete's next **meet-relative z-score**. It does not predict absolute mile times, race-winning probabilities, or financial-market results.

## Validation design

- The unit held out is the athlete identity `(sex, athlete, team)`.
- For each of the 15 athletes with multiple results, all of that athlete's results are left out when estimating the model's variance parameters.
- The athlete's first result is used to start the estimate. Each later result is predicted using only that athlete's earlier relative scores.
- The test covers 18 later results from 15 athletes.
- The comparisons are a prediction of zero (the event average), the athlete's previous score, and the athlete's average of earlier scores.
- The 90% prediction interval uses the variance estimates from the training data and a normal-distribution approximation.

## Results

| Model | Predictions | MAE (z) | RMSE (z) | Mean error (z) |
|---|---:|---:|---:|---:|
| Bayesian shrinkage | 18 | 0.824 | 1.077 | +0.138 |
| Event-mean baseline (z = 0) | 18 | 0.836 | 1.031 | +0.014 |
| Previous-score baseline | 18 | 0.915 | 1.231 | +0.579 |
| Historical-mean baseline | 18 | 0.892 | 1.206 | +0.556 |

The Bayesian model's MAE is 1.4% lower than the event-average baseline, but its RMSE is 0.047 z units higher. Its 90% prediction intervals include 16 of the 18 later results (88.9%).

## Interpretation

The results are **mixed**. Shrinkage slightly lowers the average absolute error compared with predicting the event average, and it does better than simply using the previous score. However, the event-average baseline has a lower RMSE, which means the Bayesian model makes some larger errors. The historical-average baseline is also competitive.

The sample is small: 18 later results from 15 athletes. Some athletes contribute more than one result, so the observations are not independent. The variance values are also simple method-of-moments estimates. The model does not fully account for uncertainty in those values.

## What is being predicted

The test uses a z-score calculated from the athlete's actual race field. It shows how the athlete performed compared with the other runners in that race. Since the future field's average and standard deviation are not known before the race, this is a test of whether relative performance carries over to later meets. It is not a pre-race prediction of an absolute finishing time.

## Conclusion

The model is a useful starting point for combining noisy relative-performance results, but this test does not show that it predicts better than the simpler methods. Bayesian shrinkage can help stabilize estimates, but more athletes with repeated results and a test on new races collected later would be needed before claiming reliable predictions.
