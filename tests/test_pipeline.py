import json
import tempfile
import unittest
from pathlib import Path
from ecommerce_stats.pipeline import run_pipeline

class PipelineTests(unittest.TestCase):
    def test_pipeline_writes_all_outputs_for_15000(self):
        with tempfile.TemporaryDirectory() as d:
            config = {"records":15000,"random_seed":12,"output_dir":d,"alpha":.05,
              "minimum_group_size":2,"scatter_x":"discount_pct","scatter_y":"units_sold",
              "boxplot_column":"price","group_column":"category","anova_column":"price"}
            result = run_pipeline(config)
            self.assertEqual(result["records"], 15000)
            for name in ["descriptive_summary.json","anova_results.json","analysed_catalogue.csv",
                         "analysis_report.md","scatter_trends.png","boxplots_skewness.png"]:
                path = Path(d) / name
                self.assertTrue(path.is_file(), name)
                self.assertGreater(path.stat().st_size, 0, name)
            self.assertGreater(result["elapsed_seconds"], 0)
