#!/usr/bin/env python3
"""
reel_optimizer.py - 100-Point Short-Form Reel Virality Scorer & Storyboard Generator.

Scores short-form developer/product video storyboards (Instagram Reels, YouTube Shorts,
TikTok) against 7 empirical retention & distribution signals, and generates ready-to-render
7-beat character/demo storyboards from a local repository or JSON spec.

Zero third-party dependencies (Python 3.8+ stdlib only).
"""

import argparse
import json
import re
import sys
from pathlib import Path

from . import slop_check

METRIC_RE = re.compile(
    r"(?:-\d+(?:\.\d+)?%|\b\d+(?:\.\d+)?\s*(?:%|x|ms|s|sec|min|hr|k|m|tok|tokens|stars|apps|langs|languages|lines|fps)\b|\b\d+/\d+\b|\$\d+)",
    re.IGNORECASE,
)
HASHTAG_RE = re.compile(r"(?:^|\s)(#[A-Za-z0-9_]+)")
SEND_OR_DEBATE_CTA_RE = re.compile(
    r"\b(send this|dm this|share with|tag a|which one|comment|bookmark|save this|follow)\b",
    re.IGNORECASE,
)
STATE_FLIP_RE = re.compile(r"(?:->|→|vs\.?|instead of|fixed|before|after|100/100|-\d+(?:\.\d+)?%)", re.IGNORECASE)


def _word_count(text):
    return len(re.findall(r"\b[\w'-]+\b", text or ""))


def score_reel_spec(spec):
    """Score a Reel spec dict out of 100 across 7 short-form retention dimensions.

    Expected spec keys:
      - product (str): single product/repo name
      - other_products (list[str], optional): forbidden mixed product names
      - duration_s (float): total video length in seconds
      - beats (list[dict]): each beat has {"t": float_dur, "subtitle": str, "hud": str (optional), "camera": str (optional)}
      - caption (str): post caption including hashtags
    """
    product = (spec.get("product") or "").strip()
    beats = spec.get("beats") or []
    caption = (spec.get("caption") or "").strip()
    duration_s = float(spec.get("duration_s") or sum(float(b.get("t", 2.5)) for b in beats) or 0.0)

    checks = []
    fixes = []
    total = 0

    # 1. 0-2s Hook Shock (20 pts)
    first_sub = (beats[0].get("subtitle", "") if beats else "").strip()
    first_hud = (beats[0].get("hud", "") if beats else "").strip()
    first_words = _word_count(first_sub)
    has_hook_metric = bool(METRIC_RE.search(first_sub) or METRIC_RE.search(first_hud))
    has_hook_tension = bool(
        re.search(r"\b(why|stop|still|died|dies|burned|0|zero|stalled|limit|hallucinated|crickets|429)\b", first_sub, re.I)
    )
    if first_sub and first_words <= 11 and (has_hook_metric or has_hook_tension):
        pts = 20
        status = "PASS"
        detail = f"0-2s hook is {first_words} words with immediate proof/tension (`{first_sub}`)."
    elif first_sub and (has_hook_metric or has_hook_tension):
        pts = 12
        status = "WARN"
        detail = f"Hook has tension/proof (`{first_words}` words) — trim to <=10 words for instant 0-2s read."
        fixes.append("Trim Beat 1 subtitle to <=10 words so mobile viewers read it inside 1.5 seconds.")
    else:
        pts = 4 if first_sub else 0
        status = "FAIL"
        detail = "Beat 1 lacks a concrete number or painful developer trigger."
        fixes.append("Open Beat 1 with a concrete pain/number (e.g. '14,500 tokens to edit ONE line?!' or '6 months coding -> 0 GitHub stars?!').")
    total += pts
    checks.append({"category": "0-2s Hook Shock", "score": pts, "max": 20, "status": status, "details": detail})

    # 2. Runtime Replay Sweet Spot (15 pts) — empirical 13-22s loop window
    if 13.0 <= duration_s <= 22.5:
        pts = 15
        status = "PASS"
        detail = f"Duration {duration_s:.1f}s sits inside the 13-22s high-completion replay window."
    elif 10.0 <= duration_s <= 27.0:
        pts = 10
        status = "WARN"
        detail = f"Duration {duration_s:.1f}s is acceptable; 15-20s maximizes completion + replays."
        fixes.append(f"Tighten runtime from {duration_s:.1f}s toward 15-20s to boost completion rate.")
    else:
        pts = 3
        status = "FAIL"
        detail = f"Duration {duration_s:.1f}s risks mid-reel drop-off (target 14-21s)."
        fixes.append(f"Cut runtime ({duration_s:.1f}s) down to 15-20s — >28s slideshows lose ~85% non-follower reach.")
    total += pts
    checks.append({"category": "Runtime Sweet Spot", "score": pts, "max": 15, "status": status, "details": detail})

    # 3. Camera Cut Velocity (15 pts)
    n_beats = len(beats)
    avg_cut = (duration_s / n_beats) if n_beats else 99.0
    cameras = {b.get("camera", "") for b in beats if b.get("camera")}
    if 6 <= n_beats <= 9 and 1.7 <= avg_cut <= 3.1 and len(cameras) >= 3:
        pts = 15
        status = "PASS"
        detail = f"{n_beats} beats ({avg_cut:.1f}s/cut) across {len(cameras)} distinct camera framings."
    elif n_beats >= 5 and avg_cut <= 3.8:
        pts = 10
        status = "WARN"
        detail = f"{n_beats} beats ({avg_cut:.1f}s/cut); add >=3 camera angles (wide, close-up, terminal)."
        fixes.append("Alternate >=3 camera angles (wide stage, character close-up, bot reaction, terminal overlay) every 2-2.8s.")
    else:
        pts = 3
        status = "FAIL"
        detail = f"Only {n_beats} beats ({avg_cut:.1f}s/cut) — static shots trigger swipe-away."
        fixes.append("Split into 7 fast beats (~2.3s per cut) with distinct camera zooms.")
    total += pts
    checks.append({"category": "Cut & Camera Velocity", "score": pts, "max": 15, "status": status, "details": detail})

    # 4. Subtitle Mobile Readability (15 pts)
    word_counts = [_word_count(b.get("subtitle", "")) for b in beats if b.get("subtitle")]
    max_words = max(word_counts) if word_counts else 0
    avg_words = (sum(word_counts) / len(word_counts)) if word_counts else 0.0
    if word_counts and max_words <= 12 and avg_words <= 9.5:
        pts = 15
        status = "PASS"
        detail = f"All subtitles <=12 words (max {max_words}, avg {avg_words:.1f} words/beat)."
    elif word_counts and max_words <= 16:
        pts = 9
        status = "WARN"
        detail = f"Max subtitle is {max_words} words — trim every beat to <=11 words."
        fixes.append(f"Shorten {max_words}-word subtitle to <=11 bold words so 2 lines fit cleanly.")
    else:
        pts = 2
        status = "FAIL"
        detail = "Missing subtitles or dense paragraphs on screen."
        fixes.append("Keep every beat's on-screen subtitle to 5-10 punchy words.")
    total += pts
    checks.append({"category": "Subtitle Readability", "score": pts, "max": 15, "status": status, "details": detail})

    # 5. Midpoint Visual State Flip (15 pts)
    all_text = " ".join((b.get("subtitle", "") + " " + b.get("hud", "")) for b in beats)
    huds = [b.get("hud", "") for b in beats if b.get("hud")]
    distinct_huds = len(set(huds))
    if STATE_FLIP_RE.search(all_text) and (distinct_huds >= 2 or len(METRIC_RE.findall(all_text)) >= 2):
        pts = 15
        status = "PASS"
        detail = "Clear red-pain -> green-proof state flip with concrete before/after metrics."
    else:
        pts = 5
        status = "WARN"
        detail = "Missing explicit before -> after HUD/metric flip at midpoint."
        fixes.append("Flip the top HUD pill at Beat 4-5 from red pain (e.g. 14,500 TOK) to green proof (305 TOK / 100/100).")
    total += pts
    checks.append({"category": "Midpoint State Flip", "score": pts, "max": 15, "status": status, "details": detail})

    # 6. Single-Product Focus — Never Mix Products in One Short Reel (10 pts)
    forbidden = [p.strip().lower() for p in (spec.get("other_products") or []) if p.strip()]
    if product.lower() == "dogflooded" and not forbidden:
        forbidden = ["catflooded"]
    elif product.lower() == "catflooded" and not forbidden:
        forbidden = ["dogflooded"]
    combined_lower = (all_text + "\n" + caption).lower()
    mixed_hits = [f for f in forbidden if f and f != product.lower() and f in combined_lower]
    if product and not mixed_hits:
        pts = 10
        status = "PASS"
        detail = f"100% focused on `{product}` (zero multi-product dilution)."
    else:
        pts = 0
        status = "FAIL"
        detail = f"Mixed multiple products ({', '.join(mixed_hits)}) or missing `product`."
        fixes.append(f"Remove references to {', '.join(mixed_hits)} — dedicate 1 Reel to 1 product for clear retention.")
    total += pts
    checks.append({"category": "Single-Product Focus", "score": pts, "max": 10, "status": status, "details": detail})

    # 7. Caption Anti-Slop, Hashtag Count (3-6) & Send/Debate CTA (10 pts)
    tags = HASHTAG_RE.findall(caption)
    slop_res = slop_check.analyze_text(caption) if caption else {"critical_count": 1, "score": 0}
    has_cta = bool(SEND_OR_DEBATE_CTA_RE.search(all_text + " " + caption))
    if caption and slop_res["critical_count"] == 0 and 3 <= len(tags) <= 6 and has_cta:
        pts = 10
        status = "PASS"
        detail = f"Clean caption (0 slop), {len(tags)} targeted hashtags, and explicit Send/Comment CTA."
    else:
        pts = 4 if caption else 0
        status = "WARN"
        reasons = []
        if slop_res["critical_count"] > 0:
            reasons.append(f"{slop_res['critical_count']} slop flag(s)")
        if not (3 <= len(tags) <= 6):
            reasons.append(f"{len(tags)} hashtags (target 3-6)")
        if not has_cta:
            reasons.append("missing DM-send/comment CTA")
        detail = "Caption issue: " + ", ".join(reasons)
        fixes.append("Keep caption slop-free with 3-5 targeted hashtags (not 12+) and a DM-send or question CTA.")
    total += pts
    checks.append({"category": "Caption, Hashtags & CTA", "score": pts, "max": 10, "status": status, "details": detail})

    verdict = "VIRAL READY" if total >= 90 else ("NEEDS TIGHTENING" if total >= 70 else "REWRITE BEFORE RENDER")
    return {
        "product": product or "unknown",
        "score": total,
        "verdict": verdict,
        "duration_s": round(duration_s, 2),
        "beat_count": n_beats,
        "hashtag_count": len(tags),
        "checks": checks,
        "fixes": fixes,
    }


def format_markdown(report):
    lines = [
        f"# Catflooded Reel Virality Audit: `{report['product']}`",
        f"- **Reel Virality Score:** **{report['score']}/100** ({report['verdict']})",
        f"- **Runtime:** `{report['duration_s']}s` across `{report['beat_count']}` cuts | **Hashtags:** `{report['hashtag_count']}`",
        "",
        "## Retention Scorecard",
        "| Signal | Score | Status | Details |",
        "| :--- | ---: | :--- | :--- |",
    ]
    for c in report["checks"]:
        lines.append(f"| {c['category']} | {c['score']}/{c['max']} | {c['status']} | {c['details']} |")
    if report["fixes"]:
        lines.extend(["", "## Required Upgrades Before Rendering"])
        for f in report["fixes"]:
            lines.append(f"- {f}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(
        description="Score a short-form Reel JSON storyboard out of 100 across 7 viral retention signals."
    )
    parser.add_argument("spec_file", help="Path to Reel JSON storyboard spec file.")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero if score < 90.")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Output JSON.")
    args = parser.parse_args()

    path = Path(args.spec_file)
    if not path.is_file():
        print(f"Error: file not found: {path}", file=sys.stderr)
        sys.exit(2)
    spec = json.loads(path.read_text(encoding="utf-8"))
    report = score_reel_spec(spec)
    if args.as_json:
        print(json.dumps(report, indent=2))
    else:
        print(format_markdown(report))
    if args.strict and report["score"] < 90:
        sys.exit(1)


if __name__ == "__main__":
    main()
