# The Mile Market

**A quantitative research project connecting competitive mile running, Bayesian performance estimation, and ideas from quantitative finance.**

The project studies how mile results can be standardized within their own competition fields, how repeated observations can update an estimate of typical relative performance, and how information updating relates conceptually to fair-value estimation and price discovery.

## What is real project data, and what is public here?

The empirical findings in this repository come from the author's actual research dataset, not demonstration data:

- **166 Massachusetts high-school outdoor mile performances** from six 2026 meets, collected from Athletic.net.
- **20 NCAA Division I indoor championship-final performances**, from official Flash Results pages.
- **50 elite/open road-mile performances** from the official World Athletics results for the 2026 New Balance 5th Avenue Mile.

The original high-school workbook contains identifiable school-age athlete records, so it is **not redistributed**. The repository contains actual, non-identifying aggregate outputs calculated from that workbook. The NCAA and World Athletics comparison CSVs are sourced result data, not synthetic examples. No synthetic demonstration-data CSVs are included.

The high-school source workbook is kept locally by the researcher. The data-source documentation explains the provenance and limitations of each dataset.

## Main findings

The combined research dataset contains 236 performances across 16 sex-specific event contexts. Outdoor high-school track, NCAA indoor track, and elite road-mile results are analyzed as separate contexts, not treated as interchangeable raw times.

For high-school data, each result is converted to a within-meet relative score:

\[
z_{ij}=\frac{\bar T_j-T_{ij}}{s_j}
\]

A Normal-Normal empirical-Bayes model then shrinks repeated observations toward the event-field average. The fitted observation SD is **0.871 z units**, and the estimated between-athlete SD is **0.413 z units**. These are exploratory plug-in estimates based on only 15 athletes with repeated results.

A leave-one-athlete-out evaluation covered 18 subsequent observations from 15 repeated athletes. Bayesian shrinkage produced a slightly lower MAE than predicting the event average (0.824 vs. 0.836 z), but a higher RMSE (1.077 vs. 1.031 z). The result is mixed and does not establish predictive superiority.

The finance component is conceptual. The athletic data do not contain financial quotes, order books, transactions, or positions, so the repository does not claim to estimate actual market spreads, liquidity, inventory risk, or adverse-selection losses.

## Repository contents

```text
.
├── README.md
├── FINAL_RESEARCH_REPORT.md
├── run_mile_market.py
├── evaluate_model.py
├── build_public_outputs.py
├── data/
│   ├── raw/                 # sourced NCAA and World Athletics CSVs
│   └── templates/           # input schema / blank templates
├── docs/                    # methods, sources, finance connection, research log
├── outputs/
│   └── public/              # aggregate results from the actual research dataset
├── tests/                   # self-contained code tests, no demo CSV files
├── .github/workflows/       # automated test run on pushes and pull requests
└── requirements.txt
```

The public output folder contains event-level, competition-level, and model-level summaries. It does not contain individual high-school records, athlete names, or per-athlete estimates. The public-output builder also withholds the fastest and slowest individual high-school times from summary tables and removes stale unapproved files. These aggregate files are precomputed from the private source workbook. A reader can inspect the code and published results without the workbook, but cannot independently regenerate the high-school estimates from this public repository alone.

## Reproduce the analysis locally

Requires Python 3.10+.

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

To rebuild the full analysis, place the original two-sheet high-school workbook at `data/private/high_school_2026.xlsx`, or pass its local path with `--workbook`. The first worksheet must contain boys' results and the second worksheet girls' results. Required columns are `Athlete`, `School`, `Meet`, `Date`, `Event`, `Time`, and `Season`. The optional `Time (sec)` column is checked if present.

```bash
python run_mile_market.py
python build_public_outputs.py
```

The first command writes the full analysis, including row-level records and athlete-level estimates, to the Git-ignored `outputs/private/` directory. The second command copies only a fixed allowlist of aggregate tables and reports into `outputs/public/`. It does not copy individual high-school records. Do not add row-level files to the allowlist in `build_public_outputs.py`.

Or specify paths explicitly:

```bash
python run_mile_market.py \
  --workbook /path/to/your/private_high_school_workbook.xlsx \
  --college-csv data/raw/college_ncaadi_indoor_2026.csv \
  --elite-csv data/raw/elite_open_road_mile_2026.csv \
  --output-dir outputs/private
```

The local output directory contains row-level analysis files, including athlete-level estimates. It is ignored by Git. **Do not add your high-school workbook or the generated private outputs to the public repository.** The `outputs/public/` files are the aggregate results prepared from the actual research dataset.

## Documentation

- [Final research report](FINAL_RESEARCH_REPORT.md)
- [Data sources and scope](docs/data_sources.md)
- [Model method](docs/model_method.md)
- [Quantitative-finance connection](docs/finance_connection.md)
- [Research log](docs/research_log.md)
- [Public aggregate outputs](outputs/public/README.md)

## Limitations

The high-school sample is selected rather than representative. Only 15 athletes have repeated results, and none has more than three performances. Several meet fields are small, so their means, standard deviations, and relative scores can be sensitive to individual results. The model assumes common variance parameters across the high-school sample and uses plug-in estimates. The validation target is a later meet-relative z-score, not an absolute pre-race time forecast.
