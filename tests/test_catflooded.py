import sys
import tempfile
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRIPTS_DIR = REPO_ROOT / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

import audit_repo_marketing
import slop_check
import trend_radar
import utm_builder
import viral_deconstructor


class TestSlopCheck(unittest.TestCase):
    def test_flags_ai_slop(self):
        sample = "In today's fast-paced world, revolutionize and supercharge your workflow with our blazing-fast game-changing app! 🚀✨🔥"
        res = slop_check.analyze_text(sample)
        self.assertGreaterEqual(res["critical_count"], 5)
        self.assertLess(res["score"], 50)

    def test_clean_grounded_copy_passes(self):
        sample = (
            "# FastIndex\n\n"
            "Local SQLite vector search in 1 binary. Queries 100k embeddings in 4.2ms on an M2 MacBook.\n"
        )
        res = slop_check.analyze_text(sample)
        self.assertEqual(res["critical_count"], 0)
        self.assertGreaterEqual(res["score"], 95)
        self.assertGreaterEqual(res["quantitative_proof_signals"], 2)


class TestViralDeconstructor(unittest.TestCase):
    def test_strong_viral_post_scores_high(self):
        post = (
            "Stop launching GitHub repos with 15 badges and zero GIFs.\n"
            "I built a 0-dependency Python CLI that cut README bounce by 62%.\n"
            "Save this checklist before launch day.\n"
            "Comment CAT for the free open-source repo link."
        )
        res = viral_deconstructor.deconstruct_post(post)
        self.assertGreaterEqual(res["virality_score"], 80)
        self.assertIn("Contrarian / Anti-Status-Quo", res["hook_types"])
        self.assertIn("reel_0_2s_hook", res["reusable_blueprint"]["instagram_adaptation"])


class TestTrendRadarClassification(unittest.TestCase):
    def test_hook_classification(self):
        self.assertEqual(trend_radar.classify_hook_pattern("Show HN: Catflooded – CLI growth engine"), "Show HN Launch")
        self.assertEqual(trend_radar.classify_hook_pattern("Cut CI time by 78% with local caching"), "Metric / Benchmark Proof")
        self.assertEqual(trend_radar.classify_hook_pattern("Stop writing boilerplate YAML"), "Contrarian / Replacement")
        self.assertEqual(trend_radar.classify_hook_pattern("Why most developer tools fail at launch"), "How/Why Explainer")


class TestUtmBuilder(unittest.TestCase):
    def test_add_utm_preserves_existing_query(self):
        url = utm_builder.add_utm("https://example.com/demo?ref=home", "instagram", "social", "launch-v1", "bio-link")
        self.assertIn("ref=home", url)
        self.assertIn("utm_source=instagram", url)
        self.assertIn("utm_campaign=launch-v1", url)
        self.assertIn("utm_content=bio-link", url)


class TestRepoAuditor(unittest.TestCase):
    def test_missing_readme_scores_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            rep = audit_repo_marketing.audit_repo(Path(tmp))
            self.assertEqual(rep["score"], 0)

    def test_self_repo_is_launch_ready(self):
        rep = audit_repo_marketing.audit_repo(REPO_ROOT)
        self.assertGreaterEqual(rep["score"], 90, f"Self-audit score too low: {rep}")


if __name__ == "__main__":
    unittest.main()
