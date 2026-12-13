# Public aggregate outputs

These files are real, aggregate results calculated from the project's source workbook and sourced comparison datasets. They are not synthetic demonstrations.

- `event_context_summary.csv`: one row per sex-specific competition context, with counts and time summaries.
- `level_descriptive_summary.csv`: aggregate summaries by competition level and sex.
- `model_parameters.csv`: fitted high-school model parameters and sample counts.
- `model_validation_metrics.csv`: aggregate error metrics for the four validation approaches.
- `model_validation_summary.csv`: aggregate sample and interval-coverage summary.
- `data_audit.md`: aggregate dataset audit.
- `model_validation_report.md`: aggregate validation design and interpretation.

No individual high-school records, names, or athlete-level predictions are included. Fastest and slowest times are withheld for high-school groups to avoid publishing individual results from small meet fields. The exporter preserves this rule and removes stale, unapproved files from the public output folder.
