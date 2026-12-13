from __future__ import annotations
import argparse
import json
from pathlib import Path
import sys
from ecommerce_stats.pipeline import run_pipeline

def main() -> int:
    parser = argparse.ArgumentParser(description="Run E-commerce catalogue exploratory statistics and ANOVA.")
    parser.add_argument("--config", default="config.json", help="Path to JSON configuration")
    args = parser.parse_args()
    config_path = Path(args.config)
    try:
        if not config_path.is_file():
            raise FileNotFoundError(f"Configuration file not found: {config_path}")
        config = json.loads(config_path.read_text(encoding="utf-8"))
        if not isinstance(config, dict):
            raise ValueError("Configuration root must be a JSON object")
        result = run_pipeline(config)
        print(f"SUCCESS: analysed {result['records']:,} records in {result['elapsed_seconds']:.4f} seconds")
        print(f"ANOVA: F={result['anova']['f_statistic']:.4f}, p={result['anova']['p_value']:.6g}")
        print(result["anova"]["conclusion"])
        print("OUTPUT FILES:")
        for path in result["outputs"]:
            print(f"  {path}")
        return 0
    except (OSError, ValueError, json.JSONDecodeError, KeyError, TypeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
