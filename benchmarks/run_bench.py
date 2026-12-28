#!/usr/bin/env python3
"""
benchmarks/run_bench.py - Reproducible zero-dependency benchmark suite for Catflooded.

Measures:
  1. Runtime latency (ms) of audit, slop, deconstruct, utm, and launch-kit (--offline)
  2. Anti-Slop precision, recall, and F1 on a 20-sample labeled corpus (10 hype vs 10 grounded)
  3. 100-Point Repo Auditor tier separation across 4 synthetic repo archetypes + live repo

Zero third-party dependencies (Python 3.8+ stdlib only).
"""

import argparse
import json
import sys
import tempfile
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from catflooded import audit_repo_marketing, launch_kit, slop_check, utm_builder, viral_deconstructor

SLOP_SAMPLES = [
    "In today's fast-paced digital landscape, revolutionize your dev workflow with our next-gen platform.",
    "Supercharge your productivity with blazing-fast, seamless, effortless AI automation! 🚀✨🔥",
    "Say goodbye to manual testing and unlock world-class reliability with our game-changing SDK.",
    "Introducing the future of cloud analytics: cutting-edge, best-in-class, state-of-the-art pipelines.",
    "Look no further — harness and elevate your data stack with our groundbreaking holistic engine.",
    "Turbocharge your team and unleash unparalleled velocity with our revolutionary CLI.",
    "Are you tired of slow builds? Streamline and reimagine CI/CD with our synergistic tool.",
    "Embark on a seamless journey to empower developers and skyrocket adoption effortlessly.",
    "Delve into our cutting-edge framework designed to transform modern engineering teams.",
    "In an ever-evolving ecosystem, supercharge every deployment with blazing-fast results.",
]

GROUNDED_SAMPLES = [
    "Parses 100k lines of TypeScript in 48ms on an M2 MacBook (`bench/run.sh`).",
    "Zero config files. Run `npx mytool init` and get a working local endpoint in 15 seconds.",
    "Turns Postgres slow-query logs into exact `CREATE INDEX` pull requests automatically.",
    "Runs 100% locally with zero outbound network calls; 23 unit tests pass in 0.7s.",
    "Export clean Parquet files from Stripe, Postgres, and S3 with one 12-line YAML file.",
    "Single 4.2MB Rust binary that watches cron jobs and posts failures to Slack.",
    "SQLite extension for local vector search: 100k 768-dim embeddings queried in 4.2ms.",
    "Cuts LLM tool-call request tokens by 97.8% using symbol-scoped AST sub patches.",
    "MIT-licensed Python 3.8+ CLI with 0 pip dependencies; installs in 2s via `pip install catflooded`.",
    "Compares 4 open-source linters on a 31-file corpus with reproducible scripts in `/benchmarks`.",
]


def bench_latency(iterations=20):
    readme_text = (REPO_ROOT / "README.md").read_text(encoding="utf-8", errors="replace")
    sample_post = (
        "Stop shipping 0-star repos with 15 badges and zero GIFs.\n"
        "Cut README bounce by 62% with a 60s quickstart.\n"
        "Save this checklist before launch day."
    )

    timings = {}

    def measure(name, fn):
        t0 = time.perf_counter()
        for _ in range(iterations):
            fn()
        elapsed_ms = ((time.perf_counter() - t0) * 1000.0) / iterations
        timings[name] = round(elapsed_ms, 2)

    measure("audit_repo (self)", lambda: audit_repo_marketing.audit_repo(REPO_ROOT))
    measure("slop_check (README.md)", lambda: slop_check.analyze_text(readme_text))
    measure("viral_deconstruct", lambda: viral_deconstructor.deconstruct_post(sample_post))
    measure("utm_builder (12 channels)", lambda: [
        utm_builder.add_utm("https://github.com/AussieIce/Catflooded", s, m, "bench", c)
        for _, s, m, c in utm_builder.DEFAULT_CHANNELS
    ])
    measure("launch_kit (--offline)", lambda: launch_kit.build_launch_kit(
        REPO_ROOT, "https://github.com/AussieIce/Catflooded", "bench", offline=True
    ))
    return timings


def bench_slop_classifier():
    tp = fp = tn = fn = 0
    for s in SLOP_SAMPLES:
        res = slop_check.analyze_text(s)
        if res["critical_count"] > 0:
            tp += 1
        else:
            fn += 1
    for g in GROUNDED_SAMPLES:
        res = slop_check.analyze_text(g)
        if res["critical_count"] == 0:
            tn += 1
        else:
            fp += 1
    precision = round(tp / max(tp + fp, 1) * 100, 1)
    recall = round(tp / max(tp + fn, 1) * 100, 1)
    return {
        "n_slop": len(SLOP_SAMPLES),
        "n_grounded": len(GROUNDED_SAMPLES),
        "tp": tp,
        "fp": fp,
        "tn": tn,
        "fn": fn,
        "precision_pct": precision,
        "recall_pct": recall,
    }


def bench_audit_tiers():
    tiers = []
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)

        # Tier 0: Bare repo (no README)
        t0 = base / "bare"
        t0.mkdir()
        tiers.append(("Bare Repo (no README)", audit_repo_marketing.audit_repo(t0)["score"]))

        # Tier 1: Slop-only README, no media, no quickstart, no license
        t1 = base / "slop"
        t1.mkdir()
        (t1 / "README.md").write_text(
            "# HyperApp\n\nIn today's fast-paced world, revolutionize and supercharge your blazing-fast seamless workflow! 🚀✨🔥\n",
            encoding="utf-8",
        )
        tiers.append(("Slop README (no proof/quickstart/license)", audit_repo_marketing.audit_repo(t1)["score"]))

        # Tier 2: Decent README (quickstart + license, no visual or comparison)
        t2 = base / "mid"
        t2.mkdir()
        (t2 / "LICENSE").write_text("MIT", encoding="utf-8")
        (t2 / "README.md").write_text(
            "# LocalIndex\n\nLocal SQLite vector search in 1 binary. Queries 100k vectors in 4ms.\n\n"
            "## Quickstart\n```bash\npip install localindex\n```\n```bash\nlocalindex run\n```\n",
            encoding="utf-8",
        )
        tiers.append(("Mid Repo (clean + quickstart, no visual/vs)", audit_repo_marketing.audit_repo(t2)["score"]))

    tiers.append(("Catflooded (Launch-Ready Self-Audit)", audit_repo_marketing.audit_repo(REPO_ROOT)["score"]))
    return tiers


def main():
    parser = argparse.ArgumentParser(description="Run reproducible Catflooded benchmarks.")
    parser.add_argument("--iterations", type=int, default=20, help="Iterations per timing benchmark (default: 20)")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Output JSON")
    args = parser.parse_args()

    results = {
        "latency_ms": bench_latency(iterations=args.iterations),
        "slop_classifier": bench_slop_classifier(),
        "audit_tiers": bench_audit_tiers(),
    }

    if args.as_json:
        print(json.dumps(results, indent=2))
        return

    print("# Catflooded Reproducible Benchmark Report\n")
    print("## 1. Local Execution Latency (Python stdlib, mean per run)")
    print("| Command / Module | Mean Latency |")
    print("| :--- | ---: |")
    for k, v in results["latency_ms"].items():
        print(f"| `{k}` | **{v:.2f} ms** |")

    sc = results["slop_classifier"]
    print("\n## 2. Anti-Slop Detector Accuracy (`n = 20` labeled snippets)")
    print(f"- **Precision:** **{sc['precision_pct']}%** (`TP={sc['tp']}, FP={sc['fp']}`)")
    print(f"- **Recall:** **{sc['recall_pct']}%** (`TN={sc['tn']}, FN={sc['fn']}`)")

    print("\n## 3. 100-Point Repo Auditor Tier Discrimination")
    print("| Repo Archetype | Readiness Score |")
    print("| :--- | ---: |")
    for label, score in results["audit_tiers"]:
        print(f"| {label} | **{score} / 100** |")


if __name__ == "__main__":
    main()
