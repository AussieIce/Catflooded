#!/usr/bin/env python3
"""
reel_optimizer.py - 100-Point Short-Form Reel Virality Scorer, Anti-Ad-Fatigue Guard &
Live Trend-to-Reel Storyboard Ideator.

Why most dev Reels stall at ~100 views:
  1. Premature Ad Pitch ("run uvx X" before Beat 5 smells like a commercial -> instant swipe).
  2. Format Fatigue (repeating the exact same "X tokens burned -> install tool" script).
  3. Sluggish Slide Pacing (>25s flat slideshows instead of 14-21s fast 3D/visual character cuts).

Zero third-party dependencies (Python 3.8+ stdlib only).
"""

import argparse
import json
import re
import sys
from pathlib import Path

from . import slop_check, trend_radar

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
AD_PITCH_RE = re.compile(
    r"\b(uvx\s+\w+|pip\s+install|npm\s+install|brew\s+install|check\s+out\s+my\s+repo|link\s+in\s+bio)\b",
    re.IGNORECASE,
)

ARCHETYPE_PATTERNS = [
    ("skit_betrayal", re.compile(r"\b(pov|said|lied|exit\s*0|exit\s*zero|all tests passed|betrayed|deleted|prod|fire)\b", re.I)),
    ("roast_teardown", re.compile(r"\b(roast|roasting|die at|crickets|badges|readme|slop|bounce)\b", re.I)),
    ("myth_bust", re.compile(r"\b(dumber|worse|myth|more tokens|more code|hallucinat|brain|overload)\b", re.I)),
    ("trend_hijack", re.compile(r"\b(2\s*am|hacker news|hn|trending|wave|surging|blind|timing)\b", re.I)),
    ("live_experiment", re.compile(r"\b(vs\.?|race|stress[- ]?test|challenge|50,000|experiment|benchmark)\b", re.I)),
]


def _word_count(text):
    return len(re.findall(r"\b[\w'-]+\b", text or ""))


def classify_reel_archetype(spec):
    explicit = (spec.get("archetype") or "").strip().lower()
    valid = {k for k, _ in ARCHETYPE_PATTERNS}
    if explicit in valid:
        return explicit
    beats = spec.get("beats") or []
    early_text = " ".join(b.get("subtitle", "") for b in beats[:4])
    best_arch = "generic_ad_pitch"
    best_hits = 0
    for name, rx in ARCHETYPE_PATTERNS:
        hits = len(rx.findall(early_text))
        if hits > best_hits:
            best_hits = hits
            best_arch = name
    return best_arch


def score_reel_spec(spec, prev_spec=None):
    """Score a Reel spec dict out of 100 across 7 short-form retention + anti-ad-fatigue signals."""
    product = (spec.get("product") or "").strip()
    beats = spec.get("beats") or []
    caption = (spec.get("caption") or "").strip()
    duration_s = float(spec.get("duration_s") or sum(float(b.get("t", 2.5)) for b in beats) or 0.0)
    archetype = classify_reel_archetype(spec)

    checks = []
    fixes = []
    total = 0

    # 1. 0-2s Hook Shock & Non-Commercial Opening (20 pts)
    first_sub = (beats[0].get("subtitle", "") if beats else "").strip()
    first_hud = (beats[0].get("hud", "") if beats else "").strip()
    first_words = _word_count(first_sub)
    has_hook_metric = bool(METRIC_RE.search(first_sub) or METRIC_RE.search(first_hud))
    has_hook_tension = bool(
        re.search(
            r"\b(pov|why|stop|still|died|dies|die|burned|0|zero|stalled|limit|hallucinat\w*|crickets|429|dumber|worse|lied|roast\w*|2\s*am)\b",
            first_sub,
            re.I,
        )
    )
    hook_is_ad = bool(AD_PITCH_RE.search(first_sub))
    if first_sub and not hook_is_ad and first_words <= 11 and (has_hook_metric or has_hook_tension):
        pts = 20
        status = "PASS"
        detail = f"0-2s hook ({first_words}w, `{archetype}`) lands instant tension without ad smell."
    elif first_sub and not hook_is_ad and (has_hook_metric or has_hook_tension):
        pts = 12
        status = "WARN"
        detail = f"Hook has tension (`{first_words}` words) — trim to <=10 words for instant 0-2s read."
        fixes.append("Trim Beat 1 subtitle to <=10 words so mobile viewers read it inside 1.5 seconds.")
    else:
        pts = 3 if first_sub else 0
        status = "FAIL"
        detail = "Beat 1 smells like an ad or lacks a relatable developer pain/curiosity hook."
        fixes.append("Never pitch the CLI in Beat 1 — open with a relatable dev disaster, myth, or roast.")
    total += pts
    checks.append({"category": "0-2s Hook Shock", "score": pts, "max": 20, "status": status, "details": detail})

    # 2. Runtime Replay Sweet Spot (15 pts) — empirical 13-22.5s loop window
    if 13.0 <= duration_s <= 22.5:
        pts = 15
        status = "PASS"
        detail = f"Duration {duration_s:.1f}s sits inside the 13-22.5s high-completion replay window."
    elif 10.0 <= duration_s <= 27.0:
        pts = 10
        status = "WARN"
        detail = f"Duration {duration_s:.1f}s is acceptable; 15-21s maximizes completion + replays."
        fixes.append(f"Tighten runtime from {duration_s:.1f}s toward 15-21s to boost completion rate.")
    else:
        pts = 3
        status = "FAIL"
        detail = f"Duration {duration_s:.1f}s risks mid-reel drop-off (target 14-21s)."
        fixes.append(f"Cut runtime ({duration_s:.1f}s) down to 15-21s — >28s slideshows lose ~85% non-follower reach.")
    total += pts
    checks.append({"category": "Runtime Sweet Spot", "score": pts, "max": 15, "status": status, "details": detail})

    # 3. Camera Cut Velocity (15 pts)
    n_beats = len(beats)
    avg_cut = (duration_s / n_beats) if n_beats else 99.0
    cameras = {b.get("camera", "") for b in beats if b.get("camera")}
    if 6 <= n_beats <= 9 and 1.7 <= avg_cut <= 3.2 and len(cameras) >= 3:
        pts = 15
        status = "PASS"
        detail = f"{n_beats} beats ({avg_cut:.1f}s/cut) across {len(cameras)} distinct 3D camera framings."
    elif n_beats >= 5 and avg_cut <= 3.8:
        pts = 10
        status = "WARN"
        detail = f"{n_beats} beats ({avg_cut:.1f}s/cut); add >=3 camera angles (wide, close-up, terminal)."
        fixes.append("Alternate >=3 camera angles (wide stage, dev close-up, bot reaction, terminal shot) every 2-2.8s.")
    else:
        pts = 3
        status = "FAIL"
        detail = f"Only {n_beats} beats ({avg_cut:.1f}s/cut) — static shots trigger swipe-away."
        fixes.append("Split into 7 fast beats (~2.4s per cut) with distinct camera zooms.")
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

    # 5. Anti-Ad-Fatigue Climax & State Flip (15 pts)
    # Check that CLI install commands do NOT appear in the first 55% of beats (e.g. Beats 1-3 of 7),
    # and check back-to-back archetype diversity if prev_spec is supplied.
    all_text = " ".join((b.get("subtitle", "") + " " + b.get("hud", "")) for b in beats)
    huds = [b.get("hud", "") for b in beats if b.get("hud")]
    early_cutoff = max(1, int(n_beats * 0.55))  # first 3 beats of a 7-beat reel must be 100% story/pain!
    early_pitch = any(AD_PITCH_RE.search(b.get("subtitle", "")) for b in beats[:early_cutoff])
    prev_arch = classify_reel_archetype(prev_spec) if prev_spec else None
    repeated_arch = bool(prev_arch and prev_arch == archetype and archetype != "generic_ad_pitch")

    if STATE_FLIP_RE.search(all_text) and len(set(huds)) >= 2 and not early_pitch and not repeated_arch and archetype != "generic_ad_pitch":
        pts = 15
        status = "PASS"
        detail = f"Story builds for {early_cutoff} beats before reveal; distinct `{archetype}` angle + HUD flip."
    elif STATE_FLIP_RE.search(all_text) and not early_pitch and not repeated_arch:
        pts = 11
        status = "WARN"
        detail = f"Clean delayed reveal, but angle classified as `{archetype}` — sharpen comedy/story framing."
        fixes.append("Frame Beats 1-4 as a specific dev betrayal skit, roast, myth-bust, or live trend reaction.")
    else:
        pts = 4
        status = "FAIL"
        if early_pitch:
            detail = f"Premature CLI/ad pitch inside first {early_cutoff} beats triggers viewer ad-skip."
            fixes.append(f"Move `uvx`/`pip install` out of Beats 1-{early_cutoff}; hook with pure story/pain first.")
        elif repeated_arch:
            detail = f"Back-to-back archetype fatigue (`{archetype}` repeated from previous Reel)."
            fixes.append(f"Switch archetype from `{archetype}` to another format (e.g. roast_teardown or myth_bust).")
        else:
            detail = "Missing red-pain -> green-proof state flip."
            fixes.append("Flip the top HUD pill from red pain to green proof at the climax reveal.")
    total += pts
    checks.append({"category": "Anti-Ad-Fatigue & Climax", "score": pts, "max": 15, "status": status, "details": detail})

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
        fixes.append(f"Remove references to {', '.join(mixed_hits)} — dedicate 1 Reel to 1 product.")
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

    verdict = "HYGIENE PASS (UNVERIFIED)" if total >= 90 else ("NEEDS TIGHTENING" if total >= 70 else "REWRITE BEFORE RENDER")
    return {
        "product": product or "unknown",
        "archetype": archetype,
        "score": total,
        "verdict": verdict,
        "reality_note": "Static script hygiene only — real virality is only verified by post-publish views (>500) and share/comment rate (>2%).",
        "duration_s": round(duration_s, 2),
        "beat_count": n_beats,
        "hashtag_count": len(tags),
        "checks": checks,
        "fixes": fixes,
    }


def evaluate_real_performance(views, likes=0, comments=0, shares=0, saves=0, hours_since_prev_post=None):
    """Grade real post-publish Reel performance (replaces vanity script predictions)."""
    views = max(0, int(views))
    interactions = int(likes) + int(comments) + int(shares) + int(saves)
    high_intent = int(comments) + int(shares) + int(saves)
    eng_rate = round((interactions / views * 100.0), 2) if views > 0 else 0.0
    flags = []

    if hours_since_prev_post is not None and float(hours_since_prev_post) < 18.0:
        flags.append("BURST_THROTTLE: Posted <18h after previous Reel. Cap at 1 Reel/day.")
    if 50 <= views <= 250 and high_intent == 0:
        flags.append("TEST_BUCKET_STALL: Trapped at ~100-250 views with 0 comments/shares/saves. Video reads as an ad — remove product pitch from the video.")
    if views > 0 and eng_rate < 2.0:
        flags.append(f"LOW_ENGAGEMENT: {eng_rate}% interaction rate (<2% threshold).")

    if views >= 1000 and high_intent >= 5:
        verdict = "BREAKOUT"
    elif any(f.startswith("TEST_BUCKET_STALL") for f in flags):
        verdict = "STALLED IN TEST BUCKET"
    elif any(f.startswith("BURST_THROTTLE") for f in flags):
        verdict = "THROTTLED BY CADENCE"
    else:
        verdict = "AVERAGE — ITERATE HOOK"

    return {
        "views": views,
        "likes": int(likes),
        "comments": int(comments),
        "shares": int(shares),
        "saves": int(saves),
        "engagement_rate_pct": eng_rate,
        "verdict": verdict,
        "flags": flags,
    }


def ideate_reel_angles(product, topic="ai coding agents", offline=False):
    """Synthesize 4 non-repetitive viral Reel angles backed by live high-debate trends."""
    live_signal = None
    if not offline:
        rep = trend_radar.run_radar(topic=topic, sources=["hn", "github", "devto"], limit=5)
        items = rep.get("items") or []
        if items:
            # Rank by debate intensity (comments_or_forks / max(score, 1)) * score^0.5
            ranked = sorted(
                items,
                key=lambda x: (x.get("comments_or_forks", 0) + 1) / max(x.get("score", 1), 1) * (max(x.get("score", 1), 1) ** 0.5),
                reverse=True,
            )
            live_signal = ranked[0]

    trend_title = live_signal["title"] if live_signal else f"Why developers are hitting walls with {topic}"
    return {
        "product": product,
        "topic": topic,
        "live_anchor": trend_title,
        "angles": [
            {
                "archetype": "skit_betrayal",
                "hook_0_2s": f"POV: Your AI agent says 'All tests passed!' while prod is on fire",
                "why_it_travels": "Relatable dev betrayal triggers instant DM shares to teammates.",
                "Delayed_Climax_Beat_5": f"Reveal `{product}` only at Beat 5 after the comedic disaster lands.",
            },
            {
                "archetype": "myth_bust",
                "hook_0_2s": "Feeding your AI MORE context actually makes its code WORSE.",
                "why_it_travels": "Violates common intuition -> sparks debate comments.",
                "Delayed_Climax_Beat_5": f"Show surgical before/after proof powered by `{product}`.",
            },
            {
                "archetype": "roast_teardown",
                "hook_0_2s": "Roasting why 99% of solo GitHub repos die at 3 stars.",
                "why_it_travels": "Indies pause immediately to check if their own repo commits the mistake.",
                "Delayed_Climax_Beat_5": f"Run `{product}` at Beat 5 to flip the score in milliseconds.",
            },
            {
                "archetype": "trend_hijack",
                "hook_0_2s": f"Everyone on HN is debating: '{trend_title[:48]}...'",
                "why_it_travels": "Piggybacks on active 24h developer conversation velocity.",
                "Delayed_Climax_Beat_5": f"Position `{product}` as the local 0-dollar answer.",
            },
        ],
    }


def format_markdown(report):
    lines = [
        f"# Catflooded Reel Script Hygiene Audit: `{report['product']}`",
        f"- **Script Hygiene Score:** **{report['score']}/100** ({report['verdict']})",
        f"- **Reality Check:** {report.get('reality_note', 'Requires real post-publish engagement data.')}",
        f"- **Archetype:** `{report['archetype']}` | **Runtime:** `{report['duration_s']}s` (`{report['beat_count']}` cuts) | **Hashtags:** `{report['hashtag_count']}`",
        "",
        "## Retention & Anti-Ad-Fatigue Scorecard",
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


def format_ideation_markdown(plan):
    lines = [
        f"# Catflooded Viral Reel Ideator: `{plan['product']}`",
        f"- **Live Trend Anchor:** {plan['live_anchor']}",
        "",
        "## 4 Non-Repetitive Reel Angles (Anti-Ad-Fatigue Sequenced)",
    ]
    for idx, a in enumerate(plan["angles"], 1):
        lines.extend(
            [
                f"### {idx}. `{a['archetype']}`",
                f"- **0-2s Hook:** `{a['hook_0_2s']}`",
                f"- **Why It Travels:** {a['why_it_travels']}",
                f"- **Climax Rule:** {a['Delayed_Climax_Beat_5']}",
                "",
            ]
        )
    return "\n".join(lines).rstrip()


def main():
    parser = argparse.ArgumentParser(
        description="Score a short-form Reel JSON storyboard out of 100 or ideate non-ad viral Reel angles."
    )
    parser.add_argument("spec_file", nargs="?", help="Path to Reel JSON storyboard spec file.")
    parser.add_argument("--compare", help="Optional path to previous Reel JSON spec to block back-to-back archetype fatigue.")
    parser.add_argument("--ideate", metavar="PRODUCT", help="Generate 4 non-repetitive viral Reel angles for PRODUCT.")
    parser.add_argument("--topic", default="ai coding agents", help="Live trend topic for --ideate.")
    parser.add_argument("--offline", action="store_true", help="Skip live network trend fetch during --ideate.")
    parser.add_argument("--strict", action="store_true", help="Exit non-zero if score < 90.")
    parser.add_argument("--actual-views", type=int, help="Grade real post-publish performance instead of static script hygiene.")
    parser.add_argument("--actual-likes", type=int, default=0)
    parser.add_argument("--actual-comments", type=int, default=0)
    parser.add_argument("--actual-shares", type=int, default=0)
    parser.add_argument("--actual-saves", type=int, default=0)
    parser.add_argument("--hours-since-prev", type=float, help="Hours elapsed since the previous Reel was posted.")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Output JSON.")
    args = parser.parse_args()

    if args.actual_views is not None:
        perf = evaluate_real_performance(
            views=args.actual_views,
            likes=args.actual_likes,
            comments=args.actual_comments,
            shares=args.actual_shares,
            saves=args.actual_saves,
            hours_since_prev_post=args.hours_since_prev,
        )
        if args.as_json:
            print(json.dumps(perf, indent=2))
        else:
            print(f"# Catflooded Real Reel Performance\n- **Verdict:** `{perf['verdict']}`\n- **Views:** `{perf['views']}` | **Engagement:** `{perf['engagement_rate_pct']}%`")
            for fl in perf["flags"]:
                print(f"- **Flag:** {fl}")
        return

    if args.ideate:
        plan = ideate_reel_angles(args.ideate, topic=args.topic, offline=args.offline)
        print(json.dumps(plan, indent=2) if args.as_json else format_ideation_markdown(plan))
        return

    if not args.spec_file:
        parser.error("Provide a spec_file to score, or pass --ideate <PRODUCT>.")

    path = Path(args.spec_file)
    if not path.is_file():
        print(f"Error: file not found: {path}", file=sys.stderr)
        sys.exit(2)
    spec = json.loads(path.read_text(encoding="utf-8"))
    prev_spec = None
    if args.compare:
        prev_spec = json.loads(Path(args.compare).read_text(encoding="utf-8"))
    report = score_reel_spec(spec, prev_spec=prev_spec)
    if args.as_json:
        print(json.dumps(report, indent=2))
    else:
        print(format_markdown(report))
    if args.strict and report["score"] < 90:
        sys.exit(1)


if __name__ == "__main__":
    main()
