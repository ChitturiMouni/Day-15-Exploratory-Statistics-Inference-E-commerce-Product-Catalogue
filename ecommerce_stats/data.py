from __future__ import annotations
import numpy as np
import pandas as pd

REQUIRED_COLUMNS = ["product_id", "category", "price", "discount_pct", "units_sold", "rating"]
CATEGORIES = ["Electronics", "Home", "Fashion", "Sports", "Books"]

def generate_catalogue(records: int, seed: int = 42) -> pd.DataFrame:
    if isinstance(records, bool) or not isinstance(records, int) or records < 1:
        raise ValueError("records must be a positive integer")
    rng = np.random.default_rng(seed)
    category = rng.choice(CATEGORIES, size=records, p=[.22, .20, .24, .16, .18])
    price_means = {"Electronics": 480, "Home": 115, "Fashion": 68, "Sports": 92, "Books": 24}
    price = np.array([price_means[c] for c in category]) * rng.lognormal(0, .48, records)
    discount = np.clip(rng.beta(2.0, 5.0, records) * 75, 0, 70)
    units = np.maximum(1, np.round(65 + discount * 2.0 - np.log1p(price) * 4 + rng.normal(0, 24, records))).astype(int)
    rating = np.clip(rng.normal(4.05, .55, records), 1, 5).round(2)
    return pd.DataFrame({
        "product_id": [f"P{i:06d}" for i in range(1, records + 1)],
        "category": category,
        "price": price.round(2),
        "discount_pct": discount.round(2),
        "units_sold": units,
        "rating": rating
    })

def load_and_validate(path: str) -> pd.DataFrame:
    if not path:
        raise ValueError("input_csv is empty")
    frame = pd.read_csv(path)
    missing = sorted(set(REQUIRED_COLUMNS) - set(frame.columns))
    if missing:
        raise ValueError(f"CSV is missing required columns: {', '.join(missing)}")
    if frame.empty:
        raise ValueError("CSV contains no records")
    frame = frame[REQUIRED_COLUMNS].copy()
    frame["category"] = frame["category"].astype("string").str.strip()
    for col in ["price", "discount_pct", "units_sold", "rating"]:
        frame[col] = pd.to_numeric(frame[col], errors="coerce")
    frame = frame.dropna(subset=["category"])
    frame = frame.drop_duplicates(subset=["product_id"])
    if frame.empty:
        raise ValueError("No usable records remain after validation")
    if (frame["price"].dropna() < 0).any():
        raise ValueError("price cannot be negative")
    if ((frame["discount_pct"].dropna() < 0) | (frame["discount_pct"].dropna() > 100)).any():
        raise ValueError("discount_pct must be between 0 and 100")
    if (frame["units_sold"].dropna() < 0).any():
        raise ValueError("units_sold cannot be negative")
    if ((frame["rating"].dropna() < 1) | (frame["rating"].dropna() > 5)).any():
        raise ValueError("rating must be between 1 and 5")
    for col in ["price", "discount_pct", "units_sold", "rating"]:
        if frame[col].isna().any():
            median = frame[col].median()
            if pd.isna(median):
                raise ValueError(f"{col} contains no valid numeric values")
            frame[col] = frame[col].fillna(median)
    if frame["category"].nunique() < 2:
        raise ValueError("At least two categories are required for group analysis")
    return frame.reset_index(drop=True)
