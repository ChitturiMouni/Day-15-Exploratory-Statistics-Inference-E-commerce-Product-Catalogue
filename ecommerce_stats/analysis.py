from __future__ import annotations
import numpy as np
import pandas as pd
from scipy import stats

def descriptive_summary(df: pd.DataFrame, group_column: str, value_column: str) -> dict:
    if group_column not in df or value_column not in df:
        raise ValueError("Requested summary columns are missing")
    grouped = df.groupby(group_column, observed=True)[value_column]
    rows = {}
    for name, values in grouped:
        clean = values.dropna().astype(float)
        if clean.empty:
            continue
        skew = float(stats.skew(clean, bias=False)) if len(clean) > 2 else 0.0
        rows[str(name)] = {
            "count": int(clean.size),
            "mean": float(clean.mean()),
            "median": float(clean.median()),
            "std": float(clean.std(ddof=1)) if len(clean) > 1 else 0.0,
            "skewness": skew
        }
    return {"column": value_column, "group_column": group_column, "groups": rows}

def run_one_way_anova(df: pd.DataFrame, group_column: str, value_column: str,
                      alpha: float = 0.05, minimum_group_size: int = 2) -> dict:
    if not 0 < alpha < 1:
        raise ValueError("alpha must be between 0 and 1")
    if group_column not in df or value_column not in df:
        raise ValueError("Requested ANOVA columns are missing")
    groups = []
    names = []
    for name, values in df.groupby(group_column, observed=True)[value_column]:
        clean = values.dropna().astype(float).to_numpy()
        if clean.size >= minimum_group_size:
            groups.append(clean)
            names.append(str(name))
    if len(groups) < 2:
        raise ValueError("ANOVA requires at least two groups meeting minimum_group_size")
    if any(not np.isfinite(g).all() for g in groups):
        raise ValueError("ANOVA values must be finite")
    if all(np.all(g == g[0]) for g in groups) and len({float(g[0]) for g in groups}) == 1:
        return {"groups": names, "f_statistic": 0.0, "p_value": 1.0,
                "alpha": alpha, "significant": False,
                "conclusion": "No evidence of different group means (all observations are identical)."}
    f_stat, p_value = stats.f_oneway(*groups)
    if not np.isfinite(f_stat) or not np.isfinite(p_value):
        raise ValueError("ANOVA could not produce a finite result; check group variance")
    significant = bool(p_value < alpha)
    return {
        "groups": names, "f_statistic": float(f_stat), "p_value": float(p_value),
        "alpha": float(alpha), "significant": significant,
        "conclusion": ("Reject the equal-means null hypothesis; at least one group mean differs."
                       if significant else
                       "Fail to reject the equal-means null hypothesis; evidence is insufficient.")
    }
