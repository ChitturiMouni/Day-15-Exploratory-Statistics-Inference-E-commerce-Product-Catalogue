# Design Notes

The application follows a small pipeline architecture: load or generate data, validate and clean, compute descriptive statistics and ANOVA, render plots, then export artefacts. This keeps the CLI thin and makes each analytical unit independently testable.

The synthetic generator uses a fixed seed and category-specific price distributions so the 15,000-record run is reproducible and provides meaningful group comparisons. Numeric missing values in external CSV files are median-imputed after validation; invalid ranges are rejected rather than silently corrected.

The Matplotlib Agg backend avoids display-server requirements in CI. The workflow runs tests and the full output-producing command on pushes and pull requests, then publishes outputs as an artifact.
