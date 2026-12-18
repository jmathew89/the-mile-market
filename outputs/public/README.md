# Public aggregate outputs

These files contain real summary results calculated from the project's source workbook and comparison datasets. They are not made-up examples.

- `event_context_summary.csv`: one row per sex-specific competition context, with counts and time summaries.
- `level_descriptive_summary.csv`: aggregate summaries by competition level and sex.
- `model_parameters.csv`: fitted high-school model parameters and sample counts.
- `model_validation_metrics.csv`: aggregate error metrics for the four validation approaches.
- `model_validation_summary.csv`: aggregate sample and interval-coverage summary.
- `data_audit.md`: aggregate dataset audit.
- `model_validation_report.md`: aggregate validation design and interpretation.

The public files do not include individual high-school results, names, or athlete-level predictions. The fastest and slowest times are hidden for high-school groups to avoid publishing individual results from small meet fields. The export script keeps this rule in place and removes older files that are not approved for publication.
