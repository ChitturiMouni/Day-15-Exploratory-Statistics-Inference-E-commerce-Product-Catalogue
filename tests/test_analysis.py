import unittest
import pandas as pd
from ecommerce_stats.analysis import descriptive_summary, run_one_way_anova

class AnalysisTests(unittest.TestCase):
    def setUp(self):
        self.df = pd.DataFrame({"category":["A"]*4+["B"]*4,
          "price":[10,11,9,10,30,31,29,30]})
    def test_anova_detects_mean_difference(self):
        result = run_one_way_anova(self.df, "category", "price")
        self.assertTrue(result["significant"])
        self.assertLess(result["p_value"], .05)
    def test_summary_includes_skewness(self):
        result = descriptive_summary(self.df, "category", "price")
        self.assertIn("skewness", result["groups"]["A"])
    def test_rejects_one_group(self):
        with self.assertRaisesRegex(ValueError, "at least two groups"):
            run_one_way_anova(self.df[self.df.category == "A"], "category", "price")
    def test_rejects_invalid_alpha(self):
        with self.assertRaises(ValueError): run_one_way_anova(self.df, "category", "price", 1.0)
    def test_rejects_missing_column(self):
        with self.assertRaises(ValueError): descriptive_summary(self.df, "missing", "price")
    def test_identical_values_is_safe(self):
        df = pd.DataFrame({"category":["A","A","B","B"],"price":[5,5,5,5]})
        result = run_one_way_anova(df, "category", "price")
        self.assertEqual(result["p_value"], 1.0)
        self.assertFalse(result["significant"])
