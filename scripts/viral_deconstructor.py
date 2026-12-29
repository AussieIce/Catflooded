#!/usr/bin/env python3
"""
viral_deconstructor.py - Reverse-engineer why a post goes viral and generate
a reusable hook blueprint + Instagram/social adaptation cues.

Zero third-party dependencies (Python 3.8+ stdlib only).
"""

import argparse
import json
import re
import sys
from pathlib import Path

NUMBER_RE = re.compile(
    r"(?:-\d+(?:\.\d+)?%|\b\d+/\d+\b|\$\d+|\b\d+(?:\.\d+)?\s*(?:%|\+|(?:x|ms|s|sec|min|hr|days?|weeks?|k|m|tok|tokens|apps|langs|lines|stars|users|badges|gifs|dependency|dependencies)\b))",
    re.IGNORECASE,
)
HASHTAG_RE = re.compile(r"(?:^|\s)#[A-Za-z0-9_]+")
CONTRARIAN_RE = re.compile(r"\b(stop|don't|never|wrong|myth|killed|replaced|ditching|instead of|without|actually)\b", re.IGNORECASE)
CURIOSITY_RE = re.compile(r"\b(here'?s why|here'?s how|the secret|nobody talks about|what happened|turns out|surprising|mistake)\b", re.IGNORECASE)
STORY_RE = re.compile(r"\b(i built|we built|i spent|we spent|after \d+|last week|today i|my first)\b", re.IGNORECASE)
SAVE_SHARE_RE = re.compile(r"\b(save this|bookmark|checklist|template|cheatsheet|playbook|thread|steal this|free|open[- ]source)\b", re.IGNORECASE)
CTA_RE = re.compile(r"\b(comment|link in bio|try it|star|check out|dm me|download|install|github)\b", re.IGNORECASE)


def deconstruct_post(text):
    raw_lines = [l.strip() for l in text.splitlines() if l.strip()]
    hook_line = raw_lines[0] if raw_lines else ""
    words = re.findall(r"\b\w+\b", text)
    sentences = [s.strip() for s in re.split(r"[.!?]+", text) if s.strip()]
    avg_sentence_words = round(len(words) / max(len(sentences), 1), 1)

    triggers = []
    score = 20  # baseline

    hook_types = []
    if NUMBER_RE.search(hook_line):
        hook_types.append("Quantitative Proof Lead")
        triggers.append(("Proof Shock (Hook)", "Opens with a concrete number/metric that stops passive scrolling."))
        score += 18
    if CONTRARIAN_RE.search(hook_line):
        hook_types.append("Contrarian / Anti-Status-Quo")
        triggers.append(("Pattern Interrupt", "Challenges a default habit or popular belief right in line 1."))
        score += 16
    if STORY_RE.search(hook_line):
        hook_types.append("First-Person Builder Story")
        triggers.append(("Relatable Stakes", "Uses personal stakes ('I built / spent') to earn human curiosity."))
        score += 14
    if CURIOSITY_RE.search(hook_line) or "?" in hook_line:
        hook_types.append("Open Curiosity Loop")
        triggers.append(("Curiosity Gap", "Creates an unanswered question the reader wants resolved."))
        score += 14
    if not hook_types:
        hook_types.append("Direct Statement")

    all_numbers = NUMBER_RE.findall(text)
    if len(all_numbers) >= 2:
        triggers.append(("High Proof Density", f"Contains {len(all_numbers)} quantitative anchors ({', '.join(all_numbers[:4])})."))
        score += 14
    elif len(all_numbers) == 1:
        triggers.append(("Single Proof Anchor", f"Includes concrete metric `{all_numbers[0]}`."))
        score += 8

    if SAVE_SHARE_RE.search(text):
        triggers.append(("Save / Bookmark Utility", "Frames the post as reusable value (checklist/template/open-source)."))
        score += 12

    if CTA_RE.search(text):
        triggers.append(("Explicit Conversion CTA", "Tells the reader the exact next action to take."))
        score += 8

    if avg_sentence_words <= 16 and len(raw_lines) >= 3:
        triggers.append(("Mobile-First Pacing", f"Short, scannable lines (avg {avg_sentence_words} words/sentence)."))
        score += 10

    score = min(100, score)

    # Identify missing levers to upgrade the post
    missing = []
    if not all_numbers:
        missing.append("Add at least 1 verifiable metric (speedup, % saved, setup time, or benchmark).")
    if not CONTRARIAN_RE.search(text) and not CURIOSITY_RE.search(text):
        missing.append("Sharpen line 1 with a contrast ('Stop doing X -> do Y') or open curiosity loop.")
    if not SAVE_SHARE_RE.search(text):
        missing.append("Add a saveable artifact (checklist, 1-line command, or before/after comparison).")
    if not CTA_RE.search(text):
        missing.append("End with 1 low-friction CTA (e.g., 'Save for launch day' or 'Free MIT repo in bio').")
    if avg_sentence_words > 22:
        missing.append(f"Tighten pacing (avg {avg_sentence_words} words/sentence -> aim for <=15 words/sentence).")
    hashtags = HASHTAG_RE.findall(text)
    if len(hashtags) > 6:
        missing.append(f"Trim hashtag bloat ({len(hashtags)} hashtags -> use 3-5 niche hashtags for cleaner reach).")

    blueprint = {
        "hook_formula": " + ".join(hook_types),
        "template_skeleton": [
            "Line 1 (Hook <=12 words): [Painful status quo or concrete before/after metric]",
            "Line 2 (Mechanism): [How your repo/product solves it in 1 plain sentence]",
            "Lines 3-5 (Proof Stack): [3 concrete bullets — zero buzzwords, >=1 number]",
            "Final Line (CTA): [1 exact action — Star/Install/Save/Comment keyword]",
        ],
        "instagram_adaptation": {
            "reel_0_2s_hook": hook_line[:70] if hook_line else "Show the before/after result immediately on screen.",
            "carousel_slide_1": f"Bold 4-6 word headline built on: {hook_types[0]}",
            "primary_algorithm_target": "Saves (Carousel) + DM Sends (Short Demo Reel)",
        },
    }

    return {
        "virality_score": score,
        "hook_line": hook_line,
        "hook_types": hook_types,
        "word_count": len(words),
        "avg_sentence_words": avg_sentence_words,
        "triggers_detected": [{"trigger": k, "why": v} for k, v in triggers],
        "missing_levers": missing,
        "reusable_blueprint": blueprint,
    }


def format_markdown(result, label):
    lines = [
        f"# Catflooded Viral Deconstruction: {label}",
        f"- **Virality Mechanics Score:** **{result['virality_score']}/100**",
        f"- **Hook Type:** `{', '.join(result['hook_types'])}`",
        f"- **Pacing:** {result['word_count']} words | {result['avg_sentence_words']} words/sentence",
        "",
        "## Why It Works (Detected Triggers)",
    ]
    if result["triggers_detected"]:
        for t in result["triggers_detected"]:
            lines.append(f"- **{t['trigger']}:** {t['why']}")
    else:
        lines.append("- Weak viral mechanics detected — reads like a flat announcement.")

    if result["missing_levers"]:
        lines.extend(["", "## Upgrades to Push Virality Higher"])
        for m in result["missing_levers"]:
            lines.append(f"- {m}")

    bp = result["reusable_blueprint"]
    lines.extend([
        "",
        "## Reusable Viral Blueprint",
        *[f"- {s}" for s in bp["template_skeleton"]],
        "",
        "## Instagram Adaptation",
        f"- **Reel 0–2s On-Screen Hook:** `{bp['instagram_adaptation']['reel_0_2s_hook']}`",
        f"- **Carousel Slide 1 Angle:** {bp['instagram_adaptation']['carousel_slide_1']}",
        f"- **Algorithm Target:** {bp['instagram_adaptation']['primary_algorithm_target']}",
    ])
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Deconstruct why a post goes viral and output a reusable blueprint.")
    parser.add_argument("file", nargs="?", help="Path to text/markdown file containing the post (omit to read stdin).")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Output JSON.")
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

    res = deconstruct_post(text)
    if args.as_json:
        print(json.dumps(res, indent=2))
    else:
        print(format_markdown(res, label))


if __name__ == "__main__":
    main()
