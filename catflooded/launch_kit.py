#!/usr/bin/env python3
"""
catflooded/launch_kit.py - 1-command Launch Kit generator.

Combines repo marketing audit + live trend radar (optional) + UTM link pack
into a single ready-to-execute Markdown launch brief.
Zero third-party dependencies (Python 3.8+ stdlib only).
"""

import argparse
import sys
from pathlib import Path

from . import audit_repo_marketing, trend_radar, utm_builder


def build_launch_kit(repo_path, url, campaign, topic="", offline=False):
    repo_root = Path(repo_path).resolve()
    audit = audit_repo_marketing.audit_repo(repo_root)

    lines = [
        f"# Catflooded Launch Kit: `{repo_root.name}` (`{campaign}`)",
        "",
        "## 1. Repo Marketing Readiness Audit",
        f"- **Score:** **{audit['score']}/100**",
        "",
        "| Category | Score | Status | Details |",
        "| :--- | ---: | :--- | :--- |",
    ]
    for c in audit["checks"]:
        lines.append(f"| {c['check']} | {c['earned']}/{c['possible']} | {c['status']} | {c['detail']} |")

    lines.extend(["", "### Priority Fixes Before Traffic"])
    for a in audit["actions"]:
        lines.append(f"- **[{a['priority']}] {a['check']}:** {a['fix']}")

    if not offline:
        radar = trend_radar.run_radar(topic=topic, sources=["hn", "github"], limit=4)
        lines.extend(["", "## 2. Live Trend Radar Snapshot"])
        if radar["top_hook_patterns"]:
            for pat, cnt in radar["top_hook_patterns"][:3]:
                lines.append(f"- **Trending Hook:** `{pat}` ({cnt} signal(s))")
        if radar["items"]:
            lines.extend(["", "| Source | Score | Hook Pattern | Title |", "| :--- | ---: | :--- | :--- |"])
            for it in radar["items"][:6]:
                safe_t = it["title"].replace("|", "\\|")
                lines.append(f"| {it['source']} | {it['score']} | `{it['hook_pattern']}` | [{safe_t}]({it['url']}) |")

    lines.extend([
        "",
        "## 3. UTM Tracking Links",
        "",
        "| Channel | Tagged URL |",
        "| :--- | :--- |",
    ])
    for label, source, medium, content in utm_builder.DEFAULT_CHANNELS:
        tagged = utm_builder.add_utm(url, source, medium, campaign, content)
        lines.append(f"| {label} | {tagged} |")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Generate a 1-command Markdown launch kit for a repo.")
    parser.add_argument("repo_path", nargs="?", default=".", help="Path to local repository root (default: .)")
    parser.add_argument("--url", required=True, help="Public destination URL (e.g., https://github.com/user/repo)")
    parser.add_argument("--campaign", default="launch-v1", help="UTM campaign slug (default: launch-v1)")
    parser.add_argument("--topic", default="", help="Optional topic for live trend radar")
    parser.add_argument("--offline", action="store_true", help="Skip live network trend fetches")
    parser.add_argument("--out", default="", help="Optional output file path (prints to stdout if omitted)")
    args = parser.parse_args()

    md = build_launch_kit(args.repo_path, args.url, args.campaign, topic=args.topic, offline=args.offline)
    if args.out:
        out_path = Path(args.out)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(md, encoding="utf-8")
        print(f"Wrote launch kit to {out_path}")
    else:
        print(md)


if __name__ == "__main__":
    main()
