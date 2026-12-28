#!/usr/bin/env python3
"""
slop_check.py - Anti-slop & marketing copy quality linter.

Scans a README, landing page, or social post for AI cliches, unbacked
superlatives, bloated paragraphs, emoji spam, and missing concrete proof.
Zero third-party dependencies (Python 3.8+).
"""

import argparse
import json
import re
import sys
from pathlib import Path

BANNED_VERBS = [
    "revolutionize", "revolutionizing", "revolutionizes",
    "supercharge", "supercharging", "supercharges",
    "turbocharge", "turbocharging",
    "unleash", "unleashing",
    "unlock", "unlocking",
    "elevate", "elevating",
    "empower", "empowering",
    "streamline", "streamlining",
    "skyrocket", "skyrocketing",
    "reimagine", "reimagining",
    "delve", "delving",
    "embark", "embarking",
]

BANNED_ADJECTIVES = [
    "game-changing", "game changing",
    "groundbreaking", "ground-breaking",
    "cutting-edge", "cutting edge",
    "next-gen", "next-generation", "next generation",
    "world-class", "world class",
    "best-in-class", "best in class",
    "blazing-fast", "blazing fast", "blazingly fast",
    "seamless", "seamlessly",
    "effortless", "effortlessly",
    "unparalleled",
    "state-of-the-art", "state of the art",
    "holistic",
    "synergistic",
    "revolutionary",
]

BANNED_OPENERS = [
    r"in today'?s fast[- ]paced",
    r"in an ever[- ]evolving",
    r"are you tired of\b",
    r"say goodbye to\b",
    r"look no further\b",
    r"introducing the future of\b",
    r"welcome to the future of\b",
]

HYPE_EMOJIS = ["🚀", "✨", "🔥", "💡", "🎯", "⚡", "💥", "🌟", "🎉", "🤯"]

NUMBER_PROOF_RE = re.compile(
    r"\b\d+(?:\.\d+)?\s*(?:%|\+|(?:x|ms|s|sec|min|hr|kb|mb|gb|k|m|lines|stars|users|downloads|requests)\b)",
    re.IGNORECASE,
)


def strip_code_blocks(text):
    """Replace fenced code block contents with blank lines to preserve line numbers."""
    lines = text.splitlines()
    out = []
    in_fence = False
    for line in lines:
        if line.strip().startswith("```"):
            in_fence = not in_fence
            out.append("")
            continue
        out.append("" if in_fence else line)
    return out


def analyze_text(text):
    lines = strip_code_blocks(text)
    findings = []

    verb_re = re.compile(r"\b(" + "|".join(re.escape(w) for w in BANNED_VERBS) + r")\b", re.IGNORECASE)
    adj_re = re.compile(r"\b(" + "|".join(re.escape(w) for w in BANNED_ADJECTIVES) + r")\b", re.IGNORECASE)
    opener_res = [re.compile(p, re.IGNORECASE) for p in BANNED_OPENERS]

    hype_emoji_count = 0
    long_paragraphs = 0

    for idx, line in enumerate(lines, start=1):
        stripped = line.strip()
        if not stripped:
            continue

        for m in verb_re.finditer(stripped):
            findings.append({
                "line": idx,
                "severity": "critical",
                "rule": "banned-verb",
                "match": m.group(0),
                "suggestion": "Replace hype verb with the exact concrete action or measurable delta.",
            })

        for m in adj_re.finditer(stripped):
            findings.append({
                "line": idx,
                "severity": "critical",
                "rule": "banned-adjective",
                "match": m.group(0),
                "suggestion": "Delete empty adjective or replace with a verifiable benchmark/constraint.",
            })

        for ore in opener_res:
            m = ore.search(stripped)
            if m:
                findings.append({
                    "line": idx,
                    "severity": "critical",
                    "rule": "banned-opener",
                    "match": m.group(0),
                    "suggestion": "Cut generic opener; lead directly with the problem, proof, or result.",
                })

        line_emojis = sum(stripped.count(e) for e in HYPE_EMOJIS)
        hype_emoji_count += line_emojis
        if line_emojis >= 3:
            findings.append({
                "line": idx,
                "severity": "warning",
                "rule": "emoji-spam",
                "match": f"{line_emojis} hype emojis on one line",
                "suggestion": "Trim decorative emojis; keep copy crisp and scannable.",
            })

        # Flag wall-of-text paragraphs (ignoring markdown links/tables/headings)
        if not stripped.startswith(("#", "|", "-", "*", ">", "![", "[")) and len(stripped) > 420:
            long_paragraphs += 1
            findings.append({
                "line": idx,
                "severity": "warning",
                "rule": "wall-of-text",
                "match": f"{len(stripped)} chars in one paragraph",
                "suggestion": "Split into 2-3 short lines or concrete bullets for scannability.",
            })

    non_code_text = "\n".join(lines)
    word_count = len(re.findall(r"\b\w+\b", non_code_text))
    proof_matches = NUMBER_PROOF_RE.findall(non_code_text)

    if word_count >= 120 and len(proof_matches) == 0:
        findings.append({
            "line": 1,
            "severity": "warning",
            "rule": "missing-concrete-proof",
            "match": "0 quantitative metrics found",
            "suggestion": "Add at least 1 concrete number (latency, size, % reduction, setup time, or benchmark).",
        })

    if hype_emoji_count >= 8:
        findings.append({
            "line": 1,
            "severity": "warning",
            "rule": "excessive-emojis",
            "match": f"{hype_emoji_count} total hype emojis",
            "suggestion": "Reduce decorative emojis to avoid looking like generic AI-generated copy.",
        })

    critical_count = sum(1 for f in findings if f["severity"] == "critical")
    warning_count = sum(1 for f in findings if f["severity"] == "warning")
    score = max(0, 100 - (critical_count * 12) - (warning_count * 5))

    return {
        "score": score,
        "word_count": word_count,
        "quantitative_proof_signals": len(proof_matches),
        "critical_count": critical_count,
        "warning_count": warning_count,
        "findings": findings,
    }


def format_markdown(result, label):
    status = "PASS" if result["critical_count"] == 0 and result["score"] >= 85 else "NEEDS REWRITE"
    out = [
        f"# Anti-Slop Check: {label}",
        f"- **Cleanliness Score:** {result['score']}/100 ({status})",
        f"- **Words (non-code):** {result['word_count']} | **Quantitative Proof Signals:** {result['quantitative_proof_signals']}",
        f"- **Flags:** {result['critical_count']} critical, {result['warning_count']} warnings",
        "",
    ]
    if not result["findings"]:
        out.append("No slop patterns detected.")
    else:
        out.append("| Line | Severity | Rule | Match | Fix |")
        out.append("| ---: | :--- | :--- | :--- | :--- |")
        for f in result["findings"]:
            out.append(
                f"| {f['line']} | {f['severity'].upper()} | `{f['rule']}` | `{f['match']}` | {f['suggestion']} |"
            )
    return "\n".join(out)


def main():
    parser = argparse.ArgumentParser(description="Lint marketing copy or READMEs for AI slop and fluff.")
    parser.add_argument("file", nargs="?", help="Path to markdown/text file (omit to read stdin).")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Output JSON.")
    parser.add_argument("--strict", action="store_true", help="Exit with code 1 if any critical flag is found.")
    args = parser.parse_args()

    if args.file:
        path = Path(args.file)
        if not path.is_file():
            print(f"Error: file not found: {path}", file=sys.stderr)
            sys.exit(2)
        text = path.read_text(encoding="utf-8", errors="replace")
        label = path.name
    else:
        text = sys.stdin.read()
        label = "stdin"

    result = analyze_text(text)
    if args.as_json:
        print(json.dumps(result, indent=2))
    else:
        print(format_markdown(result, label))

    if args.strict and result["critical_count"] > 0:
        sys.exit(1)


if __name__ == "__main__":
    main()
