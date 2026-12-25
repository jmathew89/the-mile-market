# The Mile Market

**A quantitative research project using competitive mile running to explore Bayesian performance estimates and ideas from quantitative finance.**

The project looks at how mile results can be compared within their own race fields, how repeated results can update an estimate of an athlete's typical performance, and how this process relates to ideas such as fair-value estimation and price discovery.

## What is real project data, and what is public here?

The results in this repository come from the actual research dataset, not made-up demonstration data:

- **166 Massachusetts high-school outdoor mile performances** from six 2026 meets, collected from Athletic.net.
- **20 NCAA Division I indoor championship-final performances**, from official Flash Results pages.
- **50 elite/open road-mile performances** from the official World Athletics results for the 2026 New Balance 5th Avenue Mile.

The original high-school workbook contains identifiable records for school-age athletes, so it is **not included** in the public repository. The repository does contain real, non-identifying summary results calculated from that workbook. The NCAA and World Athletics CSV files contain sourced race results, not synthetic examples.

The high-school source workbook is kept locally by the researcher. The data-source documentation explains the provenance and limitations of each dataset.

## Main findings

The full dataset has 236 performances across 16 sex-specific event contexts. High-school outdoor track, NCAA indoor track, and elite road-mile results are kept separate rather than treating their raw times as directly comparable.

For the high-school data, each result is compared with its own event field:

$$
z_{ij}=\frac{\bar T_j-T_{ij}}{s_j}
$$

A Normal-Normal empirical-Bayes model then pulls repeated results toward the event-field average. The estimated observation SD is **0.871 z units**, and the estimated between-athlete SD is **0.413 z units**. These are exploratory estimates based on only 15 athletes with repeated results.

The model was tested on 18 later results from 15 athletes. Bayesian shrinkage had a slightly lower MAE than predicting the event average (0.824 vs. 0.836 z), but a higher RMSE (1.077 vs. 1.031 z). The results are mixed and do not show that the model predicts better overall.

The finance connection is conceptual. The running data do not include financial quotes, order books, trades, or positions, so the project does not claim to measure actual spreads, liquidity, inventory risk, or adverse-selection losses.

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

The public output folder contains event-level, competition-level, and model summaries. It does not contain individual high-school records, athlete names, or per-athlete estimates. The public-output builder also hides the fastest and slowest individual high-school times from summary tables and removes older unapproved files. These aggregate files were prepared from the private source workbook. Readers can inspect the code and published results without the workbook, but cannot independently regenerate the high-school estimates from this public repository alone.

## Reproduce the analysis locally

Requires Python 3.10 or newer.

```bash
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
```

To rebuild the full analysis, place the original two-sheet high-school workbook at `data/private/high_school_2026.xlsx`, or pass its local path with `--workbook`. The first worksheet must contain boys' results and the second worksheet girls' results. Required columns are `Athlete`, `School`, `Meet`, `Date`, `Event`, `Time`, and `Season`. The optional `Time (sec)` column is checked if present.

```bash
python run_mile_market.py
python build_public_outputs.py
```

The first command writes the full analysis, including row-level records and athlete-level estimates, to the Git-ignored `outputs/private/` directory. The second copies only approved aggregate tables and reports into `outputs/public/`. It does not copy individual high-school results. Do not add row-level files to the allowlist in `build_public_outputs.py`.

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

The high-school sample is selected, not representative of all Massachusetts runners. Only 15 athletes have repeated results, and none has more than three performances. Some event fields are small, so their means, standard deviations, and relative scores can be affected by individual results. The model uses common variance estimates across the high-school sample. The test looks at later meet-relative z-scores, not predictions of absolute race times before a meet.

## The Mile Market Pro

A separate follow-up project uses professional road-mile results from 2024–2026 to test whether recent performances should receive more weight when estimating a runner's next race-relative result. The initial dataset, code, source registry, and preliminary evaluation are in [`mile-market-pro/`](mile-market-pro/README.md). This is a separate analysis, not an extension of the high-school dataset above.
