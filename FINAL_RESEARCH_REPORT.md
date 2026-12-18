# The Mile Market
## Using mile-race results to study performance and quantitative finance

**Final project report**  - December 2026

Uses 2026 high-school outdoor track, NCAA Division I indoor track, and elite open road-mile results

The Mile Market uses competitive mile-race results to explore how statistical models can estimate performance, account for uncertainty, and update estimates when new results come in. The dataset includes 166 Massachusetts high-school outdoor mile results, 20 NCAA Division I indoor championship-final results, and 50 elite/open road-mile results, for 236 performances in total.

The main statistical model is kept fairly simple. It compares each athlete's time with the other runners in the same sex-specific event, then uses a Normal-Normal Bayesian shrinkage model to estimate the athlete's usual performance relative to that field. We tested the model on 18 later results from 15 high-school athletes who had multiple results. The findings were mixed: the Bayesian model had a slightly lower mean absolute error than simply predicting the event average, but its root mean squared error was higher. The sample is too small to show that the model is a reliable forecasting tool.

The project also explains how these ideas connect to quantitative finance. In particular, it discusses fair-value estimates, Bayesian updating, price discovery, bid-ask spreads, liquidity, inventory risk, and adverse selection. The running dataset can be used to study performance estimates and how they change with new information. It does not include financial quotes, order books, trades, or positions, so the discussion of market-making is conceptual rather than based on measured market data.

## 1. Research motivation

This project brings together two interests: competitive distance running and quantitative finance. Race times give us measurable results that vary across athletes and competitions. Statistical models can help summarize those results, show how uncertain an estimate is, and update it when new information becomes available.

The main research question is:

> How can an athlete's typical performance relative to the field be estimated from noisy race results, and how should that estimate change when another result becomes available?

The related finance question is:

> How do quantitative estimates change as information arrives, and why do uncertainty and information quality matter to price discovery and liquidity provision?

The running data are used to study estimation and updating. The project is not a financial trading platform, and it does not use race results to measure real-world market liquidity.

## 2. Dataset and sources

### 2.1 Dataset composition

| Competition level | Context | Men | Women | Total |
|---|---|---:|---:|---:|
| High school | 2026 Massachusetts outdoor track, six meets | 89 | 77 | 166 |
| Collegiate | 2026 NCAA Division I indoor mile finals | 10 | 10 | 20 |
| Elite/open | 2026 New Balance 5th Avenue road mile | 27 | 23 | 50 |
| **Total** | **16 sex-specific event contexts** | **126** | **110** | **236** |

The combined dataset contains 218 athlete identity records when identities are counted by competition level, sex, athlete name, and team. This does not mean that there are necessarily 218 different people across every possible source.

### 2.2 High-school data

The high-school dataset contains 166 performances from six Massachusetts outdoor meets in 2026: 89 boys' and 77 girls' results. I manually collected these results from Athletic.net. The workbook does not save a separate source URL or an official result-status field for each row. This means the source is documented for the dataset as a whole, but someone cannot check each row against its original page using the workbook alone. The workbook also contains six school labels that are visibly truncated with ellipses (five instances of `Essex North Shore Agriculture...` and one `Advanced Math &amp; Science Acade...`). I have not tried to guess the missing text. An audit found that all six entries are single-observation records; none belongs to the 15 repeated-athlete histories used in the Bayesian model. Their truncation therefore does not affect the current repeated-history estimates, although it prevents reliable school-level matching.

These six meets are a selected sample, not a representative sample of all Massachusetts high-school runners.

### 2.3 Collegiate data

The collegiate sample consists of the top ten finishers in each final at the 2026 NCAA Division I Indoor Track & Field Championships, held in Fayetteville, Arkansas, March 13–14, 2026. The results pages identify the men's and women's one-mile finals and provide official final marks:

- Men's final: https://flashresults.ncaa.com/Indoor/2026/005-2-01.htm
- Women's final: https://flashresults.ncaa.com/Indoor/2026/021-2-01.htm

This is a sample of championship finalists, not all collegiate mile runners.

### 2.4 Elite/open data

The elite/open sample contains the men's and women's final results from the New Balance 5th Avenue Mile in New York on September 13, 2026. The World Athletics results page lists 27 men's finishers and 23 women's finishers:

- Results: https://worldathletics.org/competition/calendar-results/results/7242471

This is a road-mile sample. The source's displayed timing qualifier is kept in the original time field, while the numeric part is used for calculations. These road results are kept separate from track-mile results.

### 2.5 Context separation

The dataset records sex, competition level, event, date, and venue type. High-school outdoor-track, NCAA indoor-track, and elite/open road-mile results are not combined into one model or treated as directly comparable. The athletes, selection process, and race settings are different.

## 3. Data processing and descriptive analysis

The Python pipeline:

1. reads the two-sheet high-school workbook and the two supplemental result files;
2. standardizes fields and parses mile times into seconds while preserving the original time text;
3. checks required fields, time consistency, and duplicate performance keys;
4. groups results by sex-specific event context;
5. calculates context means, sample standard deviations, and relative-performance scores; and
6. fits the high-school-only shrinkage model and writes reproducible outputs.

The dataset audit found 236 performance rows across 16 sex-specific event contexts, with no exact duplicate performance keys.

The table below summarizes the selected samples. These numbers describe the datasets used here. They should not be read as direct comparisons of ability across competition levels. In the public high-school summaries, the fastest and slowest individual times are hidden, and the original workbook is kept private.

| Competition level | Sex | N | Mean | Median | Fastest | Slowest |
|---|---|---:|---:|---:|---:|---:|
| High school outdoor | Men | 89 | 5:04.0 | 4:46.6 | Withheld | Withheld |
| High school outdoor | Women | 77 | 6:03.3 | 5:53.2 | Withheld | Withheld |
| NCAA indoor final | Men | 10 | 3:59.8 | 3:59.7 | 3:58.9 | 4:01.3 |
| NCAA indoor final | Women | 10 | 4:41.6 | 4:40.9 | 4:40.1 | 4:47.6 |
| Elite/open road | Men | 27 | 3:51.1 | 3:51.4 | 3:45.0 | 4:02.4 |
| Elite/open road | Women | 23 | 4:25.1 | 4:24.8 | 4:13.8 | 4:41.5 |

## 4. The statistical model

### 4.1 Comparing a result with its field

For athlete \(i\) in event field \(j\), the model calculates:

\[
z_{ij}=\frac{\bar T_j-T_{ij}}{s_j}
\]

Here, \(T_{ij}\) is the athlete's finishing time, \(\bar T_j\) is the mean time for that sex-specific event, and \(s_j\) is the event's sample standard deviation. A positive score means the athlete ran faster than the field average.

This score puts each result in the context of its own field. It does not account for weather, track conditions, race tactics, or why certain athletes entered a particular meet. High-school field sizes range from five to 37, so scores from smaller fields may be less stable.

### 4.2 Bayesian shrinkage

The model assumes:

\[
\theta_i\sim N(0,\tau^2),\qquad z_{ij}\mid\theta_i\sim N(\theta_i,\sigma^2)
\]

In this model, \(\theta_i\) represents an athlete's underlying typical performance relative to the field. The prior is centered at the field average. The observation model allows an athlete's result to vary from race to race around that typical level.

Using the estimated variance parameters, the model updates an athlete's estimate as follows:

\[
K_n=\frac{v_{n-1}}{v_{n-1}+\sigma^2},\qquad
m_n=m_{n-1}+K_n(z_n-m_{n-1}),\qquad
v_n=(1-K_n)v_{n-1}.
\]

The updated estimate combines the previous estimate with the new result. When the model is already more certain about an athlete, it gives the next result less weight. This helps keep one unusually good or bad race from changing the estimate too much.

### 4.3 Estimated parameters

The high-school model produced these estimates:

| Parameter | Estimate |
|---|---:|
| Within-athlete observation SD, \(\sigma\) | 0.871 z units |
| Between-athlete SD, \(\tau\) | 0.413 z units |
| Within-athlete degrees of freedom used for \(\sigma^2\) | 18 |
| High-school athletes | 148 |
| Athletes with repeated results | 15 |

Of the 148 high-school athlete identities, 133 have one result, 12 have two results, and three have three results. There are not enough repeated histories to treat these parameter estimates as precise or broadly representative.

The variance estimates use a simple method-of-moments calculation. They are plug-in estimates, not the result of a full Bayesian model that also estimates uncertainty in the parameters themselves. The reported athlete intervals are therefore based on the fitted variance values and do not include all sources of parameter uncertainty.

## 5. Testing the model

### 5.1 How the test worked

The model was tested using a leave-one-athlete-out approach on the 15 high-school athletes with repeated results. For each athlete being tested, all of that athlete's results were left out when the population variance parameters were estimated. The athlete's first result was then used to start their estimate, and each later result was treated as a new observation to predict.

This gave us 18 later results from 15 athletes. We compared four approaches:

- **Bayesian shrinkage:** posterior mean after the athlete's earlier relative-performance observations;
- **Event-mean baseline:** predict \(z=0\), the event-field average;
- **Previous-score baseline:** carry forward the athlete's most recent relative score; and
- **Historical-mean baseline:** predict using the athlete's average prior relative score.

The outcome being tested is a meet-relative z-score calculated using the actual field in the later race. This is a test of how well earlier relative scores carry over to later meets. It is not a pre-race prediction of an absolute finishing time, since the later race's field average and standard deviation are not known before the race.

### 5.2 Results

| Model | Predictions | MAE (z) | RMSE (z) | Mean error (z) |
|---|---:|---:|---:|---:|
| Bayesian shrinkage | 18 | 0.824 | 1.077 | +0.138 |
| Event-mean baseline (z = 0) | 18 | 0.836 | 1.031 | +0.014 |
| Previous-score baseline | 18 | 0.915 | 1.231 | +0.579 |
| Historical-mean baseline | 18 | 0.892 | 1.206 | +0.556 |

The Bayesian model's MAE is about 1.4% lower than the event-average baseline, but its RMSE is higher by 0.047 z units. It does better than simply carrying forward the previous score, but it does not beat the event-average baseline on both error measures.

The model's 90% predictive intervals included 16 of the 18 held-out results (88.9%). Because the sample is small and several results come from the same athletes, this is not enough to show that the intervals are well calibrated.

### 5.3 Evaluation conclusion

The model gives us a reasonable way to make noisy relative-performance results less extreme, but this test does not show that it predicts better than simpler methods. The result is mixed: Bayesian shrinkage has a slightly better MAE than the event-average baseline, while the event-average baseline has a lower RMSE. A larger set of repeated athlete histories and a test using results collected strictly after the model was built would be needed before making a stronger prediction claim.

## 6. Quantitative-finance connection

This part of the project explains the connection using ideas and examples. It does not estimate financial-market behavior from the running data.

### Fair-value estimation

The model's posterior mean is its estimate of an athlete's typical performance relative to the field. This is similar to fair-value estimation, where an analyst combines available information to estimate what something is worth. The athlete estimate is not a traded financial price.

### Information arrival and price discovery

Bayesian updating shows how an estimate changes when new evidence arrives. This is related to price discovery in financial markets, where prices and estimates change as new information becomes available.

### Bid-ask spreads and liquidity

A bid-ask spread is the difference between the price a buyer is willing to pay and the price a seller is willing to accept. Liquidity describes how easily something can be bought or sold without moving its price too much. The running dataset has no financial quotes, order books, transactions, or trading volumes, so it cannot be used to calculate real spreads or measure liquidity. Any numerical spread examples are only illustrations.

### Inventory risk and adverse selection

Inventory risk is the risk that the value of something a market maker holds will change. Adverse selection is the risk of trading with someone who has better information. Both can affect how much compensation a market maker requires for providing liquidity. This project explains these ideas but does not test them with financial data.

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

The test does not show that the Bayesian model clearly outperforms simpler approaches. That is an important part of the result: a model should be judged by how it performs against basic alternatives, not by how complicated its math is. The finance section explains how uncertainty, new information, and updated estimates relate to fair-value estimation and price discovery. It also makes clear which market concepts cannot be measured using race results alone.

Overall, this is an exploratory research project with a working data pipeline, a small Bayesian model, a transparent test, and a limited but meaningful connection to quantitative finance.

## 9. Reproducing the analysis

The analysis code is in `run_mile_market.py`, `evaluate_model.py`, and `build_public_outputs.py`. The original high-school workbook is stored locally and is not included in this repository. To rerun the full analysis, place the two-sheet workbook at `data/private/high_school_2026.xlsx`, or pass its location using `--workbook`.

Install the required packages and run the tests:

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
