# Main empirical model

The integrated pipeline uses one compact model for the repeated high-school athlete histories. It is exploratory and is not presented as a validated race-time forecasting system.

## 1. Put each performance in context

For each sex-specific meet field, calculate:

\[
z_{ij}=\frac{\bar T_j-T_{ij}}{s_j}
\]

where \(T_{ij}\) is athlete \(i\)'s time in meet \(j\), \(\bar T_j\) is that field's mean time, and \(s_j\) is its sample standard deviation. Positive values indicate a faster-than-field-average performance.

This is a relative measure, not an adjustment for track conditions, weather, selection, or competition quality. It should be interpreted within the event context used to calculate it.

## 2. Shrink noisy observations toward the group mean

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

The updated estimate is a weighted combination of the previous estimate and the new observation. The weight on new information declines as posterior uncertainty shrinks.

## 3. Important limitations

- Variance parameters are estimated from a small number of repeated high-school athlete histories using a simple method-of-moments calculation.
- The current model uses plug-in variance estimates rather than jointly estimating all parameters in a fully Bayesian model.
- Meet-relative z-scores can change with the composition of the field. They do not isolate intrinsic ability from selection or competition differences.
- Only 15 high-school athletes have repeated results in the current workbook, and most have two results.
- The model's credible intervals are conditional on the estimated variance parameters and model assumptions.
- No claim of reliable out-of-sample forecasting is made.

The output should be described as an exploratory estimate of typical performance relative to the athlete's observed meet fields, not an absolute finishing-time forecast or a race-winning probability.
