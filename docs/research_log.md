# Research log

## Dataset

- High-school input: 166 manually collected Massachusetts outdoor 1 Mile results from six 2026 meet contexts, 89 boys and 77 girls.
- Collegiate comparison: 20 official NCAA Division I Indoor mile-final results.
- Elite/open comparison: 50 official New Balance 5th Avenue road-mile final results.
- The settings remain separate because indoor track, outdoor track, and road results are not directly interchangeable.

## Analysis decisions

1. Audit the high-school workbook for missing fields, time consistency, duplicate performance keys, meet coverage, and repeated athlete histories.
2. Calculate z-scores within each sex-specific meet field.
3. Fit a compact Normal-Normal empirical-Bayes shrinkage model to repeated high-school histories.
4. Compare the resulting estimates with simple baselines using a leave-one-athlete-out evaluation.
5. Keep the finance discussion focused on the mathematics of estimation and information updates. Do not present athletic results as financial-market data.

## Current findings

- The high-school workbook contains 148 athlete identities. 133 have one result, 12 have two, and three have three.
- Fifteen athletes have repeated results, producing 18 subsequent observations for the exploratory validation.
- The fitted observation SD is 0.871 z units; the between-athlete SD is 0.413 z units.
- Bayesian shrinkage has lower MAE than the event-average baseline (0.824 vs. 0.836 z), but higher RMSE (1.077 vs. 1.031 z). The result is mixed.

## Limits and release policy

- The high-school sample is selected, not representative of all Massachusetts runners.
- Meet fields are sometimes small, and repeated histories are sparse.
- The validation is about later meet-relative z-scores, not absolute time forecasts.
- The finance discussion is conceptual because the athletic dataset contains no financial quotes, order books, or transactions.
- The raw high-school workbook and per-athlete outputs are kept private. The public repository includes actual aggregate summaries, not fabricated demonstration datasets.
