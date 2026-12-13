# [Day 15] Exploratory Statistics Inference: E-commerce Product Catalogue

A reproducible Python project that analyses **15,000 product records**, plots scatter trends and category boxplots, calculates descriptive statistics and skewness, and performs one-way ANOVA.

## Quick start (Windows PowerShell)

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
python main.py
```

The default run creates a deterministic 15,000-record sample and writes all results to `output/`. The command prints the record count, measured runtime, ANOVA result, and every output path.

## Outputs

- `scatter_trends.png` — scatter plot of discount percentage against units sold, coloured by category.
- `boxplots_skewness.png` — price distributions by category; medians, IQRs and outliers help inspect skew.
- `descriptive_summary.json` — count, mean, median, standard deviation and skewness per category.
- `anova_results.json` — F-statistic, p-value, alpha and decision.
- `analysed_catalogue.csv` — validated analysis dataset.
- `analysis_report.md` — concise interpretation, runtime and statistical cautions.

## Use your own CSV

Set `input_csv` in `config.json` to a CSV path. Required columns: `product_id, category, price, discount_pct, units_sold, rating`. Numeric blanks are median-imputed; duplicate product IDs are removed. Invalid ranges and missing required columns are rejected with a readable error.

## Tests

```powershell
python -m unittest discover -s tests -v
```

The GitHub Actions workflow runs tests and the 15,000-record analysis on every push and pull request, for Python 3.11 and 3.12. It uploads the generated `output/` folder as a workflow artifact.

## Configuration

Edit `config.json` to change record count, random seed, output folder, input CSV, significance threshold, and plot/statistics columns. No analysis settings are hard-coded into the CLI.

## Design notes and error handling

- Modular separation: data generation/validation, statistical analysis, plots, pipeline and CLI.
- Deterministic synthetic data makes tests and demos reproducible.
- Input validation checks schema, numeric ranges, categories and empty datasets.
- Plots use Matplotlib's non-interactive `Agg` backend for CI/server compatibility.
- CLI exits with code 2 and a clear message for invalid config, missing files or invalid data.
- Output files are created only in the configured output directory.

## Statistical interpretation

One-way ANOVA tests the null hypothesis that all category means are equal. A small p-value indicates evidence that at least one mean differs, but does not identify which groups differ. Check independence, within-group normality and homogeneity of variance. Consider Welch's ANOVA or Kruskal–Wallis if assumptions are not credible. Boxplots and skewness are descriptive diagnostics, not formal assumption tests.

## Security checks

No credentials, tokens or network calls are required. CSV paths are supplied locally through configuration. Use trusted input files, avoid committing private customer data, and review dependencies before deployment. Generated output may contain the input data; do not publish sensitive catalogues.

## Trade-offs

Synthetic data is safe, reproducible and guarantees a 15,000-row benchmark, but it does not represent a real retailer. Median imputation is simple and robust for a demo, but can reduce variance and distort relationships. Standard one-way ANOVA is easy to interpret but relies on assumptions; post-hoc tests are not included. PNG outputs are portable, while JSON and CSV remain machine-readable.
