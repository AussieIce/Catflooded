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
    distribute,
    launch_kit,
    mcp_server,
    pulse,
    reel_optimizer,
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


class TestReelOptimizer(unittest.TestCase):
    def test_viral_3d_dialogue_reel_scores_100(self):
        spec = {
            "product": "Dogflooded",
            "archetype": "myth_bust",
            "duration_s": 17.5,
            "beats": [
                {"t": 2.4, "camera": "wide", "hud": "CONTEXT ROT | 14,500 TOK", "subtitle": "Why pasting MORE code makes your AI DUMBER"},
                {"t": 2.5, "camera": "dev_closeup", "hud": "CONTEXT ROT | 14,500 TOK", "subtitle": "Every tool turn re-sends 14,500 tokens!"},
                {"t": 2.5, "camera": "bot_closeup", "hud": "CONTEXT ROT | 14,500 TOK", "subtitle": "My brain overloaded and hallucinated line 404!"},
                {"t": 2.5, "camera": "wide", "hud": "AST SLICE | 305 TOK", "subtitle": "Feed ONLY the exact AST function instead."},
                {"t": 2.6, "camera": "terminal", "hud": "-98% FIXED | 305 TOK", "subtitle": "1 command slices it: uvx dogflooded"},
                {"t": 2.5, "camera": "dev_closeup", "hud": "-98% FIXED | 305 TOK", "subtitle": "14,500 -> 305 tokens across 20 apps!"},
                {"t": 2.5, "camera": "wide", "hud": "-98% FIXED | 305 TOK", "subtitle": "Send this to a dev hitting 429 limits!"},
            ],
            "caption": (
                "14,500 tokens -> 305 tokens (-97.9%) with 1 local command.\n"
                "Run `uvx dogflooded` across Claude, Gemini, Cursor & Codex (MIT, 0 deps).\n"
                "Send this to a dev hitting rate limits + comment which model you code with.\n"
                "#aicoding #opensource #github #devtools"
            ),
        }
        rep = reel_optimizer.score_reel_spec(spec)
        self.assertEqual(rep["score"], 100, f"Expected 100, got: {rep}")
        self.assertEqual(rep["verdict"], "HYGIENE PASS (UNVERIFIED)")
        self.assertIn("reality_note", rep)

    def test_penalizes_early_ad_pitch_and_repeated_archetype(self):
        base = {
            "product": "Dogflooded",
            "archetype": "skit_betrayal",
            "duration_s": 16.8,
            "beats": [
                {"t": 2.4, "camera": "wide", "hud": "FAIL", "subtitle": "POV: Your AI said EXIT ZERO on red tests"},
                {"t": 2.4, "camera": "dev_closeup", "hud": "FAIL", "subtitle": "Run uvx dogflooded right now in beat 2!"},
                {"t": 2.4, "camera": "bot_closeup", "hud": "FAIL", "subtitle": "Too early ad pitch triggers swipe."},
                {"t": 2.4, "camera": "terminal", "hud": "OK", "subtitle": "100 -> 10 tokens fixed."},
                {"t": 2.4, "camera": "dev_closeup", "hud": "OK", "subtitle": "Works locally."},
                {"t": 2.4, "camera": "bot_closeup", "hud": "OK", "subtitle": "Zero deps."},
                {"t": 2.4, "camera": "wide", "hud": "OK", "subtitle": "Send this to a dev!"},
            ],
            "caption": "Clean test post in 4ms. Send this to a dev.\n#github #opensource #devtools",
        }
        rep_early = reel_optimizer.score_reel_spec(base)
        cats = {c["category"]: c["status"] for c in rep_early["checks"]}
        self.assertEqual(cats["Anti-Ad-Fatigue & Climax"], "FAIL")

        # Fix early pitch, then verify back-to-back same archetype also gets caught
        base["beats"][1]["subtitle"] = "Because tail -5 swallowed the crash!"
        rep_clean = reel_optimizer.score_reel_spec(base)
        self.assertEqual(rep_clean["score"], 100)
        rep_dup = reel_optimizer.score_reel_spec(base, prev_spec=base)
        cats_dup = {c["category"]: c["status"] for c in rep_dup["checks"]}
        self.assertEqual(cats_dup["Anti-Ad-Fatigue & Climax"], "FAIL")

    def test_ideate_reel_angles_offline(self):
        plan = reel_optimizer.ideate_reel_angles("Catflooded", topic="github repos", offline=True)
        self.assertEqual(len(plan["angles"]), 4)
        archetypes = {a["archetype"] for a in plan["angles"]}
        self.assertIn("roast_teardown", archetypes)
        self.assertIn("skit_betrayal", archetypes)

    def test_penalizes_long_mixed_product_slideshow_with_hashtag_bloat(self):
        spec = {
            "product": "Dogflooded",
            "duration_s": 35.0,
            "beats": [
                {"t": 17.5, "camera": "flat", "subtitle": "Check out our new update today for developers everywhere"},
                {"t": 17.5, "camera": "flat", "subtitle": "Use Dogflooded and Catflooded together right now"},
            ],
            "caption": "New update " + " ".join(f"#tag{i}" for i in range(12)),
        }
        rep = reel_optimizer.score_reel_spec(spec)
        self.assertLess(rep["score"], 40)
        cats = {c["category"]: c["status"] for c in rep["checks"]}
        self.assertEqual(cats["Single-Product Focus"], "FAIL")
        self.assertEqual(cats["Runtime Sweet Spot"], "FAIL")

    def test_cli_reel_strict(self):
        with tempfile.TemporaryDirectory() as td:
            p = Path(td) / "reel.json"
            p.write_text(
                json.dumps(
                    {
                        "product": "Catflooded",
                        "archetype": "roast_teardown",
                        "duration_s": 16.8,
                        "beats": [
                            {"t": 2.4, "camera": "wide", "hud": "25/100 ROAST | 0 STARS", "subtitle": "Roasting why 99% of repos die at 3 stars"},
                            {"t": 2.4, "camera": "dev_closeup", "hud": "25/100 ROAST | 0 STARS", "subtitle": "14 badges, 0 screenshots, AI slop README!"},
                            {"t": 2.4, "camera": "bot_closeup", "hud": "25/100 ROAST | 0 STARS", "subtitle": "Developers bounce in 4 seconds flat."},
                            {"t": 2.4, "camera": "wide", "hud": "100/100 LAUNCH READY", "subtitle": "Audit every conversion leak before launch."},
                            {"t": 2.4, "camera": "terminal", "hud": "100/100 LAUNCH READY", "subtitle": "Run uvx catflooded audit . in 4ms"},
                            {"t": 2.4, "camera": "dev_closeup", "hud": "100/100 LAUNCH READY", "subtitle": "25/100 -> 100/100 + Live HN Trend Radar!"},
                            {"t": 2.4, "camera": "wide", "hud": "100/100 LAUNCH READY", "subtitle": "Send this to a dev launching a repo!"},
                        ],
                        "caption": (
                            "25/100 -> 100/100 launch readiness in 4ms (`uvx catflooded audit .`).\n"
                            "Free MIT CLI + AI skill with zero API keys. Send this to a dev shipping solo.\n"
                            "#github #opensource #indiedev #devtools"
                        ),
                    }
                ),
                encoding="utf-8",
            )
            res = run_cli("reel", str(p), "--strict")
            self.assertEqual(res.returncode, 0, res.stderr + res.stdout)
            self.assertIn("100/100", res.stdout)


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


class TestPulseTelemetry(unittest.TestCase):
    def test_diagnoses_zero_referrers_burst_throttle_and_test_bucket_stall(self):
        gh = {
            "repo": "AussieIce/Catflooded",
            "available": True,
            "stars": 1,
            "forks": 1,
            "views_14d": 37,
            "unique_views_14d": 27,
            "latest_day_views": 0,
            "clones_14d": 217,
            "unique_clones_14d": 93,
            "referrers": [{"referrer": "github.com", "count": 3, "uniques": 1}],
        }
        pypi = {"package": "catflooded", "available": True, "last_day": 169, "last_week": 388, "last_month": 388}
        social = pulse.analyze_social_log([
            {"id": "r14", "views": 120, "likes": 0, "comments": 0, "shares": 0, "posted_at": "2026-12-30T08:00:00Z"},
            {"id": "r15", "views": 119, "likes": 1, "comments": 0, "shares": 0, "posted_at": "2026-12-30T08:15:00Z"},
            {"id": "r16", "views": 120, "likes": 1, "comments": 0, "shares": 0, "posted_at": "2026-12-30T08:30:00Z"},
        ])
        diag = pulse.diagnose_funnel(gh, pypi, social)
        codes = {f["code"] for f in diag["findings"]}
        self.assertEqual(diag["verdict"], "DISTRIBUTION BLOCKED")
        self.assertIn("LOW_HUMAN_TRAFFIC", codes)
        self.assertIn("ZERO_EXTERNAL_REFERRERS", codes)
        self.assertIn("CLONE_BOT_NOISE", codes)
        self.assertIn("PYPI_MIRROR_NOISE", codes)
        self.assertIn("BURST_POST_THROTTLE", codes)
        self.assertIn("TEST_BUCKET_STALL", codes)

    def test_cli_pulse_offline_json(self):
        res = run_cli("pulse", ".", "--offline", "--json")
        self.assertEqual(res.returncode, 0, res.stderr)
        data = json.loads(res.stdout)
        self.assertIn("diagnosis", data)


class TestDistributeEngine(unittest.TestCase):
    def test_distribute_offline_with_dogflooded_flywheel_and_zero_slop(self):
        plan = distribute.run_distribute(
            repo_path=str(REPO_ROOT),
            topic="mcp server",
            dogflooded_flywheel=True,
            offline=True,
        )
        self.assertTrue(plan["awesome_lists"])
        self.assertTrue(plan["high_intent_threads"])
        self.assertIn("dogflooded_readme_footer", plan["drafts"])
        self.assertIn("Dogflooded", plan["drafts"]["show_hn"])
        for name, chk in plan["slop_check"].items():
            self.assertEqual(chk["critical_flags"], 0, f"Slop detected in draft {name}: {chk}")

    def test_cli_distribute_offline(self):
        res = run_cli("distribute", ".", "--topic", "ai coding", "--dogflooded-flywheel", "--offline")
        self.assertEqual(res.returncode, 0, res.stderr)
        self.assertIn("Catflooded Distribution Plan", res.stdout)
        self.assertIn("Dogflooded", res.stdout)


class TestReelRealPerformance(unittest.TestCase):
    def test_detects_test_bucket_stall_and_burst_throttle(self):
        perf = reel_optimizer.evaluate_real_performance(
            views=118, likes=1, comments=0, shares=0, saves=0, hours_since_prev_post=0.5
        )
        self.assertEqual(perf["verdict"], "STALLED IN TEST BUCKET")
        joined = " ".join(perf["flags"])
        self.assertIn("BURST_THROTTLE", joined)
        self.assertIn("TEST_BUCKET_STALL", joined)

    def test_cli_reel_actual_views(self):
        res = run_cli("reel", "--actual-views", "1500", "--actual-likes", "80", "--actual-comments", "12", "--actual-shares", "25", "--json")
        self.assertEqual(res.returncode, 0, res.stderr)
        data = json.loads(res.stdout)
        self.assertEqual(data["verdict"], "BREAKOUT")


class TestMCPServer(unittest.TestCase):
    def test_initialize_list_and_call_tools(self):
        init = mcp_server.handle_request({"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {}})
        self.assertEqual(init["result"]["serverInfo"]["name"], "catflooded")

        listed = mcp_server.handle_request({"jsonrpc": "2.0", "id": 2, "method": "tools/list"})
        names = {t["name"] for t in listed["result"]["tools"]}
        self.assertEqual(names, {"cat_pulse", "cat_distribute", "cat_audit", "cat_slop", "cat_reel"})

        call = mcp_server.handle_request({
            "jsonrpc": "2.0",
            "id": 3,
            "method": "tools/call",
            "params": {"name": "cat_distribute", "arguments": {"path": str(REPO_ROOT), "topic": "mcp", "dogflooded_flywheel": True, "offline": True}},
        })
        self.assertFalse(call["result"].get("isError"))
        self.assertIn("Catflooded Distribution Plan", call["result"]["content"][0]["text"])


if __name__ == "__main__":
    unittest.main()
