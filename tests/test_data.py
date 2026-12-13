import tempfile
import unittest
from pathlib import Path
import pandas as pd
from ecommerce_stats.data import generate_catalogue, load_and_validate

class DataTests(unittest.TestCase):
    def test_generates_exactly_15000(self):
        df = generate_catalogue(15000, 42)
        self.assertEqual(len(df), 15000)
        self.assertEqual(df["product_id"].nunique(), 15000)
    def test_deterministic(self):
        pd.testing.assert_frame_equal(generate_catalogue(30, 7), generate_catalogue(30, 7))
    def test_rejects_zero_records(self):
        with self.assertRaises(ValueError): generate_catalogue(0)
    def test_rejects_bool_records(self):
        with self.assertRaises(ValueError): generate_catalogue(True)
    def test_csv_validation_and_median_imputation(self):
        frame = pd.DataFrame([
            ["a", "Books", 10, 5, 2, 4.0],
            ["b", "Home", None, 10, 3, 4.5],
            ["c", "Books", 30, 15, 4, 3.5]
        ], columns=["product_id","category","price","discount_pct","units_sold","rating"])
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "in.csv"; frame.to_csv(p, index=False)
            result = load_and_validate(str(p))
        self.assertEqual(len(result), 3)
        self.assertEqual(result.loc[1, "price"], 20)
    def test_rejects_missing_columns(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "bad.csv"; pd.DataFrame({"product_id":["x"]}).to_csv(p, index=False)
            with self.assertRaisesRegex(ValueError, "missing required columns"):
                load_and_validate(str(p))
    def test_rejects_invalid_discount(self):
        frame = pd.DataFrame([["a","Books",10,101,2,4],["b","Home",20,5,3,3]],
          columns=["product_id","category","price","discount_pct","units_sold","rating"])
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "bad.csv"; frame.to_csv(p, index=False)
            with self.assertRaisesRegex(ValueError, "discount_pct"):
                load_and_validate(str(p))
