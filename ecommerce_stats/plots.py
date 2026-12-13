from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

def create_plots(df: pd.DataFrame, output_dir: str, scatter_x: str, scatter_y: str,
                 boxplot_column: str, group_column: str) -> list[str]:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    for col in [scatter_x, scatter_y, boxplot_column, group_column]:
        if col not in df.columns:
            raise ValueError(f"Plot column not found: {col}")
    created = []
    fig, ax = plt.subplots(figsize=(9, 5.5))
    for category, part in df.groupby(group_column, observed=True):
        ax.scatter(part[scatter_x], part[scatter_y], s=12, alpha=.35, label=str(category))
    ax.set(title=f"{scatter_y} vs {scatter_x}", xlabel=scatter_x, ylabel=scatter_y)
    ax.legend(title=group_column, fontsize=8)
    ax.grid(alpha=.2)
    fig.tight_layout()
    path = out / "scatter_trends.png"
    fig.savefig(path, dpi=140)
    plt.close(fig)
    created.append(str(path))

    order = sorted(df[group_column].dropna().astype(str).unique())
    samples = [df.loc[df[group_column].astype(str) == name, boxplot_column].dropna() for name in order]
    fig, ax = plt.subplots(figsize=(9, 5.5))
    version = tuple(int(part) for part in matplotlib.__version__.split(".")[:2])
    label_kw = {"tick_labels": order} if version >= (3, 9) else {"labels": order}
    ax.boxplot(samples, showfliers=True, patch_artist=True, **label_kw)
    ax.set(title=f"{boxplot_column} distribution and skewness by {group_column}",
           xlabel=group_column, ylabel=boxplot_column)
    ax.grid(axis="y", alpha=.2)
    fig.tight_layout()
    path = out / "boxplots_skewness.png"
    fig.savefig(path, dpi=140)
    plt.close(fig)
    created.append(str(path))
    return created
