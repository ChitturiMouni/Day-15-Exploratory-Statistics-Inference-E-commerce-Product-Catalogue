from __future__ import annotations
import json
from pathlib import Path
import time
import pandas as pd
from .data import generate_catalogue, load_and_validate
from .analysis import descriptive_summary, run_one_way_anova
from .plots import create_plots

def run_pipeline(config: dict) -> dict:
    started = time.perf_counter()
    records = config.get("records", 15000)
    seed = config.get("random_seed", 42)
    input_csv = config.get("input_csv", "")
    if input_csv:
        df = load_and_validate(input_csv)
        data_source = f"CSV: {input_csv}"
    else:
        df = generate_catalogue(records, seed)
        data_source = "deterministic synthetic catalogue"
    output_dir = Path(config.get("output_dir", "output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    group_col = config.get("group_column", "category")
    value_col = config.get("anova_column", "price")
    summary = descriptive_summary(df, group_col, value_col)
    anova = run_one_way_anova(df, group_col, value_col,
                              float(config.get("alpha", .05)),
                              int(config.get("minimum_group_size", 2)))
    plots = create_plots(df, str(output_dir),
                         config.get("scatter_x", "discount_pct"),
                         config.get("scatter_y", "units_sold"),
                         config.get("boxplot_column", "price"), group_col)
    summary_path = output_dir / "descriptive_summary.json"
    anova_path = output_dir / "anova_results.json"
    csv_path = output_dir / "analysed_catalogue.csv"
    report_path = output_dir / "analysis_report.md"
    summary_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    anova_path.write_text(json.dumps(anova, indent=2), encoding="utf-8")
    df.to_csv(csv_path, index=False)
    elapsed = time.perf_counter() - started
    report = f"""# Exploratory Statistics Inference Report

- Records analysed: **{len(df):,}**
- Data source: {data_source}
- Runtime (generation/load, validation, statistics, plots and exports): **{elapsed:.4f} seconds**
- Grouping variable: `{group_col}`
- ANOVA variable: `{value_col}`

## ANOVA verification

- F-statistic: {anova['f_statistic']:.6f}
- p-value: {anova['p_value']:.8g}
- Significance level: {anova['alpha']}
- Decision: **{'Significant' if anova['significant'] else 'Not significant'}**
- Interpretation: {anova['conclusion']}

## Skewness and descriptive statistics

See `descriptive_summary.json` for per-category count, mean, median, standard deviation and skewness. Positive skewness indicates a longer right tail; negative skewness indicates a longer left tail. Boxplots show medians, interquartile ranges and potential outliers.

## Generated visualisations

- `scatter_trends.png`
- `boxplots_skewness.png`

## Statistical cautions

ANOVA tests whether all group means are equal; a significant result does not identify which pairs differ. Independence, approximate within-group normality and reasonably similar variances should be assessed. Consider Welch's ANOVA or a non-parametric alternative if assumptions are materially violated. Statistical significance is not proof of causation.
"""
    report_path.write_text(report, encoding="utf-8")
    return {"records": len(df), "elapsed_seconds": elapsed, "anova": anova,
            "outputs": [str(summary_path), str(anova_path), str(csv_path), str(report_path)] + plots}
