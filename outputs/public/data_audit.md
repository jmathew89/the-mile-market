# The Mile Market data audit

Total performance rows: **236**

## Count by competition level

| Level | Performances | Athletes (within level) | Events |
|---|---:|---:|---:|
| Collegiate | 20 | 20 | 2 |
| Elite/Open | 50 | 50 | 2 |
| High School | 166 | 148 | 12 |

Exact duplicate performance keys: **0**

## What to keep in mind

- High-school observations are outdoor track miles.
- The NCAA sample is the men's and women's Division I indoor mile finals on a banked 200m track.
- The elite/open sample is the New Balance 5th Avenue road mile.
- Raw finishing times across these three settings should not be treated as directly comparable.
- Relative z-scores compare an athlete with the other runners in the same event field. They do not account for every difference in athlete selection or venue conditions.
- The Bayesian shrinkage model uses only the high-school data. The college and road-mile results are included for comparison, not to train the model.
- The model is still exploratory. It has not been shown to reliably predict future performances.
