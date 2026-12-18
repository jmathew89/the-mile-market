# Research log

## Dataset

- High-school input: 166 manually collected Massachusetts outdoor 1 Mile results from six 2026 meet contexts, 89 boys and 77 girls.
- Collegiate comparison: 20 official NCAA Division I Indoor mile-final results.
- Elite/open comparison: 50 official New Balance 5th Avenue road-mile final results.
- The settings remain separate because indoor track, outdoor track, and road results are not directly interchangeable.

## Analysis steps

1. Check the high-school workbook for missing fields, time consistency, duplicate result keys, meet coverage, and repeated athlete histories.
2. Calculate z-scores within each sex-specific event field.
3. Fit a Normal-Normal empirical-Bayes shrinkage model to the repeated high-school histories.
4. Compare the model with simple baselines using a leave-one-athlete-out test.
5. Keep the finance discussion focused on estimation and updating. Do not present race results as financial-market data.

## Current findings

- The high-school workbook contains 148 athlete identities. 133 have one result, 12 have two, and three have three.
- Fifteen athletes have repeated results, giving 18 later results for the exploratory test.
- The fitted observation SD is 0.871 z units; the between-athlete SD is 0.413 z units.
- Bayesian shrinkage has lower MAE than the event-average baseline (0.824 vs. 0.836 z), but higher RMSE (1.077 vs. 1.031 z). The result is mixed.

## Limits and public release

- The high-school sample is selected and does not represent all Massachusetts runners.
- Meet fields are sometimes small, and repeated histories are sparse.
- The test is about later meet-relative z-scores, not predictions of absolute race times.
- The finance discussion is conceptual because the athletic dataset contains no financial quotes, order books, or transactions.
- The original high-school workbook and per-athlete output files are kept private. The public repository contains real aggregate results, not demonstration data.
