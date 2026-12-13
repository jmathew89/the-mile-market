# The Mile Market
## Quantitative analysis of competitive mile performance

**Final project report**  
**Prepared:** December 13, 2026  
**Project scope:** 2026 high-school outdoor track, NCAA Division I indoor track, and elite/open road-mile results

---

## Abstract

The Mile Market is a quantitative research project that uses competitive mile-race results to explore performance estimation, uncertainty, and ideas from quantitative finance. The project combines 166 manually collected Massachusetts high-school outdoor mile results with 20 NCAA Division I indoor championship-final results and 50 elite/open road-mile results, for 236 performances in total.

The main empirical model is intentionally compact. It converts each athlete's time into a standardized score relative to the sex-specific field in that event, then applies normal-normal Bayesian shrinkage to estimate an athlete's typical relative performance. A leave-one-athlete-out evaluation of 18 subsequent observations from 15 repeated high-school athletes shows mixed results: the Bayesian model slightly improves mean absolute error over predicting the event average, but has higher root mean squared error. The sample is too small to claim reliable forecasting.

The finance component explains how fair-value estimates, Bayesian information updating, price discovery, bid-ask spreads, liquidity, inventory risk, and adverse selection are related. The athletic dataset supports the performance-estimation and information-updating work, but it does not contain financial quotes, order books, trades, or positions. Therefore, market-microstructure examples are conceptual and illustrative, not empirical market estimates.

## 1. Research motivation

The project connects two interests: competitive distance running and quantitative finance. Mile performances provide measurable observations that vary across athletes and competitions. Statistical models can summarize those observations, quantify uncertainty, and update estimates when new results become available.

The central empirical question is:

> How can an athlete's typical performance relative to the field be estimated from noisy race results, and how should that estimate change when another result becomes available?

The finance question is related but distinct:

> How do quantitative estimates change as information arrives, and why do uncertainty and information quality matter to price discovery and liquidity provision?

The project uses running data to study the estimation and updating mathematics. It does not create a financial trading platform or measure real-world market liquidity from race results.

## 2. Dataset and sources

### 2.1 Dataset composition

| Competition level | Context | Men | Women | Total |
|---|---|---:|---:|---:|
| High school | 2026 Massachusetts outdoor track, six meets | 89 | 77 | 166 |
| Collegiate | 2026 NCAA Division I indoor mile finals | 10 | 10 | 20 |
| Elite/open | 2026 New Balance 5th Avenue road mile | 27 | 23 | 50 |
| **Total** | **16 sex-specific event contexts** | **126** | **110** | **236** |

The combined file contains 218 athlete identity records when identities are counted within competition level, sex, athlete name, and team. This is not a claim that there are 218 unique people across all possible identity sources.

### 2.2 High-school data

The high-school dataset contains 166 performances from six Massachusetts outdoor meets in 2026: 89 boys' and 77 girls' results. The project author manually collected these results from Athletic.net. The workbook does not preserve an individual source URL or an official-status field for each row. Consequently, the dataset's Athletic.net provenance is documented at the dataset level, but row-by-row source auditing cannot be reconstructed from the workbook alone. The workbook also contains six school labels that are visibly truncated with ellipses (five instances of `Essex North Shore Agriculture...` and one `Advanced Math &amp; Science Acade...`). These labels have not been guessed or silently expanded. An audit found that all six entries are single-observation records; none belongs to the 15 repeated-athlete histories used in the Bayesian model. Their truncation therefore does not affect the current repeated-history estimates, although it prevents reliable school-level matching.

The high-school sample is a selected collection of six meets, not a representative sample of all Massachusetts high-school runners.

### 2.3 Collegiate data

The collegiate sample consists of the top ten finishers in each final at the 2026 NCAA Division I Indoor Track & Field Championships, held in Fayetteville, Arkansas, March 13–14, 2026. The results pages identify the men's and women's one-mile finals and provide official final marks:

- Men's final: https://flashresults.ncaa.com/Indoor/2026/005-2-01.htm
- Women's final: https://flashresults.ncaa.com/Indoor/2026/021-2-01.htm

This is a championship-final sample, not a representative sample of all collegiate mile runners.

### 2.4 Elite/open data

The elite/open sample contains the men's and women's final results from the New Balance 5th Avenue Mile in New York on September 13, 2026. The World Athletics results page lists 27 men's finishers and 23 women's finishers:

- Results: https://worldathletics.org/competition/calendar-results/results/7242471

This is an elite/open road-mile sample. The source's displayed timing qualifier is preserved in the raw time field; the numeric portion is parsed for numeric summaries. The road-mile results are kept separate from track-mile results.

### 2.5 Context separation

The project records sex, competition level, event, date, and venue type. High-school outdoor-track, NCAA indoor-track, and elite/open road-mile times are not pooled into one model or treated as directly interchangeable. Their participant selection and race environments differ.

## 3. Data processing and descriptive analysis

The integrated Python pipeline:

1. reads the two-sheet high-school workbook and the two supplemental result files;
2. standardizes fields and parses mile times into seconds while preserving the original time text;
3. checks required fields, time consistency, and duplicate performance keys;
4. groups results by sex-specific event context;
5. calculates context means, sample standard deviations, and relative-performance scores; and
6. fits the high-school-only shrinkage model and writes reproducible outputs.

The current dataset audit found 236 performance rows across 16 sex-specific event contexts and no exact duplicate performance keys.

Descriptive sample summaries are shown below. They describe the selected samples only and should not be interpreted as direct comparisons of ability across competition levels. For the public high-school sample, fastest and slowest individual times are withheld; the original workbook is kept private.

| Competition level | Sex | N | Mean | Median | Fastest | Slowest |
|---|---|---:|---:|---:|---:|---:|
| High school outdoor | Men | 89 | 5:04.0 | 4:46.6 | Withheld | Withheld |
| High school outdoor | Women | 77 | 6:03.3 | 5:53.2 | Withheld | Withheld |
| NCAA indoor final | Men | 10 | 3:59.8 | 3:59.7 | 3:58.9 | 4:01.3 |
| NCAA indoor final | Women | 10 | 4:41.6 | 4:40.9 | 4:40.1 | 4:47.6 |
| Elite/open road | Men | 27 | 3:51.1 | 3:51.4 | 3:45.0 | 4:02.4 |
| Elite/open road | Women | 23 | 4:25.1 | 4:24.8 | 4:13.8 | 4:41.5 |

## 4. Main empirical model

### 4.1 Relative-performance score

For athlete \(i\) in event field \(j\), the model calculates:

\[
z_{ij}=\frac{\bar T_j-T_{ij}}{s_j}
\]

where \(T_{ij}\) is the athlete's finishing time, \(\bar T_j\) is the mean time in that sex-specific event field, and \(s_j\) is the field's sample standard deviation. A positive score indicates a faster-than-field-average performance.

This score gives each result context within its own field. It does not adjust for weather, track conditions, tactical circumstances, or the selection of athletes into a particular meet. Field sizes vary, from five to 37 in the high-school event contexts, so scores from smaller fields can be less stable.

### 4.2 Bayesian shrinkage

The model assumes:

\[
\theta_i\sim N(0,\tau^2),\qquad z_{ij}\mid\theta_i\sim N(\theta_i,\sigma^2)
\]

Here, \(\theta_i\) represents an athlete's latent typical relative performance. The prior is centered at the event-field average, while the observation model allows individual race results to vary around the athlete's latent level.

With plug-in estimates of the variance parameters, the sequential update is:

\[
K_n=\frac{v_{n-1}}{v_{n-1}+\sigma^2},\qquad
m_n=m_{n-1}+K_n(z_n-m_{n-1}),\qquad
v_n=(1-K_n)v_{n-1}.
\]

The update combines the previous estimate with the new observation. When posterior uncertainty is smaller, the next observation receives less weight.

### 4.3 Estimated parameters

The integrated high-school fit produced:

| Parameter | Estimate |
|---|---:|
| Within-athlete observation SD, \(\sigma\) | 0.871 z units |
| Between-athlete SD, \(\tau\) | 0.413 z units |
| Within-athlete degrees of freedom used for \(\sigma^2\) | 18 |
| High-school athletes | 148 |
| Athletes with repeated results | 15 |

Of the 148 high-school athlete identities, 133 have one result, 12 have two results, and three have three results. There are not yet enough repeated histories to treat these estimates as precise or broadly generalizable.

The variance estimates use a simple method-of-moments approach. They are plug-in estimates rather than a joint posterior over all model parameters. Consequently, the reported athlete intervals are conditional on the fitted variance values and do not include full hyperparameter uncertainty.

## 5. Model evaluation

### 5.1 Evaluation design

A leave-one-athlete-out evaluation was run on the 15 athletes with repeated high-school histories. For each held-out athlete, all of that athlete's observations were excluded when estimating the population variance parameters. The athlete's first result was then used to initialize their individual estimate, and each later result was evaluated as a held-out subsequent observation.

This produced 18 subsequent observations from 15 athletes. Four approaches were compared:

- **Bayesian shrinkage:** posterior mean after the athlete's earlier relative-performance observations;
- **Event-mean baseline:** predict \(z=0\), the event-field average;
- **Previous-score baseline:** carry forward the athlete's most recent relative score; and
- **Historical-mean baseline:** predict using the athlete's average prior relative score.

The evaluated outcome is a meet-relative z-score calculated from the athlete's actual event field. This is a retrospective test of relative-performance persistence. It is not a pre-race forecast of an absolute finishing time, because the future event field's mean and standard deviation are not known before the race.

### 5.2 Results

| Model | Predictions | MAE (z) | RMSE (z) | Mean error (z) |
|---|---:|---:|---:|---:|
| Bayesian shrinkage | 18 | 0.824 | 1.077 | +0.138 |
| Event-mean baseline (z = 0) | 18 | 0.836 | 1.031 | +0.014 |
| Previous-score baseline | 18 | 0.915 | 1.231 | +0.579 |
| Historical-mean baseline | 18 | 0.892 | 1.206 | +0.556 |

The Bayesian model's MAE is approximately 1.4% lower than the event-mean baseline, but its RMSE is higher by 0.047 z units. It performs better than carrying forward the previous score, but does not clearly outperform the simplest event-mean baseline across both error measures.

The model's nominal 90% predictive intervals cover 16 of the 18 held-out observations (88.9%). Given the small and clustered sample, this is not enough to establish calibration.

### 5.3 Evaluation conclusion

The model demonstrates a reasonable way to stabilize noisy relative-performance observations, but this validation does not establish predictive superiority. The defensible finding is mixed: Bayesian shrinkage slightly improves MAE over the event-mean baseline, while the event-mean baseline has lower RMSE. More repeated histories and genuinely forward-in-time validation would be needed before claiming reliable predictive performance.

## 6. Quantitative-finance connection

The finance component is conceptual and mathematical. It is not estimated from financial-market data.

### Fair-value estimation

The model's posterior mean is a model-implied estimate of an athlete's typical relative performance. This provides an analogy to fair-value estimation, where an analyst combines available evidence to estimate an underlying quantity. It is not a traded financial price.

### Information arrival and price discovery

Bayesian updating demonstrates how an estimate changes when new observations arrive. This is conceptually related to price discovery, where market estimates adjust as information enters a market.

### Bid-ask spreads and liquidity

A bid-ask spread is the difference between a buyer's bid and a seller's ask. Liquidity describes the ability to transact without materially moving a price. The race dataset has no financial quotes, order books, transaction records, or trading volumes, so the project cannot estimate actual spreads or liquidity. Numerical spread examples are illustrative only.

### Inventory risk and adverse selection

Inventory risk is exposure from holding a position while its value changes. Adverse selection is the risk of transacting with a better-informed participant. These are distinct considerations in liquidity provision and can contribute to the compensation a market maker requires. The project's treatment is explanatory, not an empirical market-making test.

## 7. Limitations

1. **Small longitudinal sample:** only 15 high-school athletes have repeated results, and none has more than three observations.
2. **Selected meet fields:** the six high-school meets are not a representative sample of Massachusetts runners. The championship field is particularly selective.
3. **Small event contexts:** several high-school fields contain only five to nine results, making their means, standard deviations, and z-scores sensitive to individual performances.
4. **No environmental covariates:** the workbook does not include weather, track surface, wind, race tactics, or other conditions that may affect performance.
5. **Incomplete row-level provenance:** high-school results were manually collected from Athletic.net, but the workbook does not retain individual result URLs or result-status fields. Six school labels are visibly truncated with ellipses. All six affected entries are single-observation records and are not part of the repeated-athlete histories used in the model, but the labels would need source confirmation before any school-level analysis.
6. **Model assumptions:** the normal-normal shrinkage model assumes a common prior and observation variance across the pooled high-school sample. It uses estimated plug-in variance parameters and omits uncertainty in those parameters.
7. **Limited validation:** the 18 validation targets come from only 15 athletes and are not independent. The test is about subsequent relative scores, not absolute time forecasts.
8. **Different competition settings:** NCAA indoor and elite road-mile results are descriptive comparison samples only. They are not used to train the high-school model, and raw times across the three settings are not directly interchangeable.
9. **No financial-market dataset:** the project does not contain market prices, order books, transactions, or positions. Market microstructure conclusions are conceptual rather than empirically estimated.

## 8. Conclusion

The Mile Market combines real athletic performance data with statistical estimation and quantitative-finance ideas. Its main empirical contribution is a reproducible pipeline that standardizes mile results within their event fields and applies Bayesian shrinkage to estimate typical relative performance. The project also makes the limitations of that estimate visible through comparison with simple baselines and a small leave-one-athlete-out evaluation.

The evaluation does not show that the Bayesian model decisively outperforms simpler alternatives. That is an important result: a model should be judged by its performance against baselines, not by mathematical complexity alone. The finance component shows how uncertainty, information arrival, and updated estimates relate to fair-value thinking and price discovery, while clearly separating conceptual market theory from what the athletic data can measure.

The project is best presented as an exploratory quantitative research project with an implemented data pipeline, a modest Bayesian model, a transparent validation exercise, and a carefully bounded connection to quantitative finance.

## 9. Reproducibility and public data boundary

The analysis pipeline is included in `run_mile_market.py`, `evaluate_model.py`, and `build_public_outputs.py`. The original high-school workbook is kept locally by the researcher and is not distributed in this repository. To rerun the full analysis, place that two-sheet workbook at `data/private/high_school_2026.xlsx` or pass its path using `--workbook`.

Install dependencies and run the self-contained tests:

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

Run the full analysis locally:

```bash
python run_mile_market.py
python build_public_outputs.py
```

The first command writes row-level records and athlete-level estimates to `outputs/private/`, which is excluded from Git. The second exports an allowlisted set of aggregate outputs to `outputs/public/`, removes stale unapproved files, and withholds fastest and slowest individual high-school times from public summary tables. The repository contains actual aggregate findings computed from the research data, but the original high-school workbook is required to regenerate them.

## 10. Source references

1. Athletic.net: manually collected 2026 Massachusetts high-school outdoor mile results. Individual result URLs were not retained in the workbook.
2. Flash Results, 2026 NCAA Indoor Championships, Men's 1 Mile Final: https://flashresults.ncaa.com/Indoor/2026/005-2-01.htm
3. Flash Results, 2026 NCAA Indoor Championships, Women's 1 Mile Final: https://flashresults.ncaa.com/Indoor/2026/021-2-01.htm
4. World Athletics, New Balance 5th Avenue Mile, September 13, 2026: https://worldathletics.org/competition/calendar-results/results/7242471
