# Main empirical model

The pipeline uses one main model for athletes who have multiple high-school results. It is an exploratory model, not a proven system for predicting race times.

## 1. Compare each result with its event field

For each sex-specific meet field, calculate:

\[
z_{ij}=\frac{\bar T_j-T_{ij}}{s_j}
\]

where \(T_{ij}\) is athlete \(i\)'s time in meet \(j\), \(\bar T_j\) is that field's mean time, and \(s_j\) is its sample standard deviation. Positive values indicate a faster-than-field-average performance.

This score puts a result in context, but it does not adjust for weather, track conditions, race tactics, or which athletes entered the meet. It should be interpreted within the event field used to calculate it.

## 2. Pull unusually high or low results toward the average

The model assumes:

\[
\theta_i\sim N(0,\tau^2),\qquad z_{ij}\mid\theta_i\sim N(\theta_i,\sigma^2)
\]

Here, \(\theta_i\) is the athlete's latent typical relative performance, \(\tau\) describes between-athlete variation, and \(\sigma\) describes within-athlete observation variation.

With plug-in estimates for \(\tau^2\) and \(\sigma^2\), the sequential normal-normal update is:

\[
K_n=\frac{v_{n-1}}{v_{n-1}+\sigma^2},\quad
m_n=m_{n-1}+K_n(z_n-m_{n-1}),\quad
v_n=(1-K_n)v_{n-1}.
\]

The new estimate is a weighted average of the previous estimate and the latest result. When the model has become more certain about an athlete, it gives the next result less weight.

## 3. Important limits

- Variance parameters are estimated from a small number of repeated high-school athlete histories using a simple method-of-moments calculation.
- The current model uses plug-in variance estimates rather than jointly estimating all parameters in a fully Bayesian model.
- Meet-relative z-scores can change with the composition of the field. They do not isolate intrinsic ability from selection or competition differences.
- Only 15 high-school athletes have repeated results in the current workbook, and most have two results.
- The model's credible intervals are conditional on the estimated variance parameters and model assumptions.
- No claim of reliable out-of-sample forecasting is made.

The output should be described as an exploratory estimate of an athlete's typical performance relative to the fields they raced in. It is not an absolute finishing-time prediction or a probability of winning.
