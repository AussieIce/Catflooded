import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from catflooded import (
    __version__,
    audit_repo_marketing,
    launch_kit,
    slop_check,
    trend_radar,
    utm_builder,
    viral_deconstructor,
)


def run_cli(*args, stdin_text=None):
    return subprocess.run(
        [sys.executable, str(REPO_ROOT / "scripts" / "catflooded_cli.py"), *args],
        input=stdin_text,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        universal_newlines=True,
        cwd=str(REPO_ROOT),
    )


class TestSlopCheck(unittest.TestCase):
    def test_flags_ai_slop_verbs_adjectives_openers_and_emojis(self):
        sample = (
            "In today's fast-paced world, revolutionize and supercharge your workflow "
            "with our blazing-fast game-changing app! 🚀✨🔥"
        )
        res = slop_check.analyze_text(sample)
        self.assertGreaterEqual(res["critical_count"], 5)
        self.assertGreaterEqual(res["warning_count"], 1)
        self.assertLess(res["score"], 50)

    def test_ignores_words_inside_fenced_code_blocks(self):
        sample = (
            "# Clean Tool\n\n"
            "Parses 50k lines in 12ms locally.\n\n"
            "```python\n"
            "# revolutionize supercharge blazing-fast game-changing\n"
            "```\n"
        )
        res = slop_check.analyze_text(sample)
        self.assertEqual(res["critical_count"], 0)
        self.assertEqual(res["score"], 100)

    def test_flags_wall_of_text_and_missing_numbers(self):
        long_para = " ".join(["This tool helps developers manage projects better"] * 18)
        res = slop_check.analyze_text(long_para)
        rules = {f["rule"] for f in res["findings"]}
        self.assertIn("wall-of-text", rules)
        self.assertIn("missing-concrete-proof", rules)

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

    def test_flat_post_reports_missing_levers(self):
        post = "We released a new version of our software today with some general updates for everyone."
        res = viral_deconstructor.deconstruct_post(post)
        self.assertLess(res["virality_score"], 50)
        self.assertGreaterEqual(len(res["missing_levers"]), 3)


class TestTrendRadar(unittest.TestCase):
    def test_hook_classification_all_categories(self):
        self.assertEqual(trend_radar.classify_hook_pattern("Show HN: Catflooded – CLI growth engine"), "Show HN Launch")
        self.assertEqual(trend_radar.classify_hook_pattern("Cut CI time by 78% with local caching"), "Metric / Benchmark Proof")
        self.assertEqual(trend_radar.classify_hook_pattern("Stop writing boilerplate YAML"), "Contrarian / Replacement")
        self.assertEqual(trend_radar.classify_hook_pattern("Why most developer tools fail at launch"), "How/Why Explainer")
        self.assertEqual(trend_radar.classify_hook_pattern("I built a local SQLite profiler"), "Builder Story / Release")
        self.assertEqual(trend_radar.classify_hook_pattern("Is serverless actually cheaper?"), "Curiosity Question")
        self.assertEqual(trend_radar.classify_hook_pattern("SQLite 3.47 release notes"), "Direct Statement")

    def test_summarize_patterns_orders_by_frequency(self):
        items = [
            {"hook_pattern": "Show HN Launch"},
            {"hook_pattern": "Metric / Benchmark Proof"},
            {"hook_pattern": "Show HN Launch"},
        ]
        summary = trend_radar.summarize_patterns(items)
        self.assertEqual(summary[0], ("Show HN Launch", 2))
        self.assertEqual(summary[1], ("Metric / Benchmark Proof", 1))

    def test_run_radar_handles_unknown_source_and_network_error(self):
        with mock.patch.object(trend_radar, "fetch_hn", side_effect=OSError("offline")):
            rep = trend_radar.run_radar(topic="python", sources=["hn", "bogus"], limit=2)
        self.assertEqual(rep["item_count"], 0)
        self.assertEqual(len(rep["errors"]), 2)
        md = trend_radar.format_markdown(rep)
        self.assertIn("Fetch Warnings", md)


class TestUtmBuilder(unittest.TestCase):
    def test_add_utm_preserves_existing_query(self):
        url = utm_builder.add_utm(
            "https://example.com/demo?ref=home", "instagram", "social", "launch-v1", "bio-link"
        )
        self.assertIn("ref=home", url)
        self.assertIn("utm_source=instagram", url)
        self.assertIn("utm_campaign=launch-v1", url)
        self.assertIn("utm_content=bio-link", url)

    def test_default_channels_include_instagram_and_github(self):
        sources = {s for _, s, _, _ in utm_builder.DEFAULT_CHANNELS}
        self.assertIn("instagram", sources)
        self.assertIn("github", sources)
        self.assertIn("hackernews", sources)


class TestRepoAuditor(unittest.TestCase):
    def test_missing_readme_scores_zero(self):
        with tempfile.TemporaryDirectory() as tmp:
            rep = audit_repo_marketing.audit_repo(Path(tmp))
            self.assertEqual(rep["score"], 0)

    def test_detects_broken_relative_links_and_missing_license(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "README.md").write_text(
                "# Demo\n\nLocal CLI that parses 10k rows in 5ms.\n\n![Missing](assets/missing.png)\n",
                encoding="utf-8",
            )
            rep = audit_repo_marketing.audit_repo(root)
            action_checks = {a["check"] for a in rep["actions"]}
            self.assertIn("Link Integrity", action_checks)
            self.assertIn("Trust & Community Files", action_checks)

    def test_detects_package_json_and_cargo_metadata(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "package.json").write_text(
                json.dumps({"name": "demo", "description": "Fast CLI", "keywords": ["cli"], "homepage": "https://x.io"}),
                encoding="utf-8",
            )
            meta = audit_repo_marketing.inspect_package_metadata(root)
            self.assertEqual(meta["manifest"], "package.json")
            self.assertTrue(meta["has_description"])
            self.assertTrue(meta["has_keywords"])

    def test_self_repo_scores_launch_ready(self):
        rep = audit_repo_marketing.audit_repo(REPO_ROOT)
        self.assertGreaterEqual(rep["score"], 95, f"Self-audit score too low: {rep}")


class TestLaunchKit(unittest.TestCase):
    def test_offline_launch_kit_contains_audit_and_utm(self):
        md = launch_kit.build_launch_kit(
            REPO_ROOT, "https://github.com/AussieIce/Catflooded", "launch-v1", offline=True
        )
        self.assertIn("Catflooded Launch Kit", md)
        self.assertIn("utm_source=instagram", md)
        self.assertIn("100/100", md)


class TestCLIEndToEnd(unittest.TestCase):
    def test_cli_version_and_help(self):
        res_v = run_cli("--version")
        self.assertEqual(res_v.returncode, 0)
        self.assertIn(__version__, res_v.stdout)

        res_h = run_cli("--help")
        self.assertEqual(res_h.returncode, 0)
        self.assertIn("launch-kit", res_h.stdout)

    def test_cli_unknown_command_exits_2(self):
        res = run_cli("nonexistent")
        self.assertEqual(res.returncode, 2)

    def test_cli_slop_strict_fails_on_slop_and_passes_on_clean(self):
        bad = run_cli("slop", "--strict", stdin_text="Revolutionize your blazing-fast workflow!")
        self.assertEqual(bad.returncode, 1)

        good = run_cli("slop", "--strict", stdin_text="Runs 20 tests in 15ms with zero dependencies.")
        self.assertEqual(good.returncode, 0)

    def test_cli_audit_json(self):
        res = run_cli("audit", ".", "--json")
        self.assertEqual(res.returncode, 0)
        data = json.loads(res.stdout)
        self.assertGreaterEqual(data["score"], 95)

    def test_cli_utm_csv_and_extra(self):
        res = run_cli(
            "utm",
            "--url", "https://github.com/AussieIce/Catflooded",
            "--campaign", "v1-0-1",
            "--format", "csv",
            "--extra", "Lobsters:lobsters:social:launch",
        )
        self.assertEqual(res.returncode, 0)
        self.assertIn("utm_source=lobsters", res.stdout)
        self.assertIn("utm_source=instagram", res.stdout)

    def test_cli_deconstruct_json(self):
        res = run_cli("deconstruct", "--json", stdin_text="Stop shipping 0-star repos. Cut bounce by 50%.")
        self.assertEqual(res.returncode, 0)
        data = json.loads(res.stdout)
        self.assertIn("virality_score", data)

    def test_cli_launch_kit_offline(self):
        res = run_cli(
            "launch-kit", ".",
            "--url", "https://github.com/AussieIce/Catflooded",
            "--campaign", "v1-0-2",
            "--offline",
        )
        self.assertEqual(res.returncode, 0)
        self.assertIn("Catflooded Launch Kit", res.stdout)

    def test_benchmark_script_runs_cleanly(self):
        res = subprocess.run(
            [sys.executable, str(REPO_ROOT / "benchmarks" / "run_bench.py"), "--iterations", "2", "--json"],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            universal_newlines=True,
            cwd=str(REPO_ROOT),
        )
        self.assertEqual(res.returncode, 0, res.stderr)
        data = json.loads(res.stdout)
        self.assertEqual(data["slop_classifier"]["precision_pct"], 100.0)
        self.assertEqual(data["slop_classifier"]["recall_pct"], 100.0)


if __name__ == "__main__":
    unittest.main()
