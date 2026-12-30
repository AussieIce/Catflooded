#!/usr/bin/env python3
"""
catflooded/pulse.py - Real Traction & Funnel Telemetry for GitHub, PyPI & Social.

Replaces vanity self-grades with verifiable external numbers:
  - GitHub repo stats (stars, forks, issues, topics, homepage)
  - GitHub traffic views, clones, and top referrers (via `gh api` when authenticated)
  - PyPI recent downloads (with explicit bot/mirror baseline noise warnings)
  - Social post cadence & engagement diagnostics (burst-throttle & test-bucket stall detection)
  - Optional snapshot history (`.catflooded/pulse_history.jsonl`) for real period deltas

Zero third-party dependencies (Python 3.8+ stdlib only).
"""

import argparse
import datetime
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

USER_AGENT = "Catflooded/1.1.0 (+https://github.com/AussieIce/Catflooded)"
TIMEOUT = 10


def _http_get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def _run_gh_json(endpoint):
    """Call `gh api <endpoint>` when GitHub CLI is available and authenticated."""
    try:
        proc = subprocess.run(
            ["gh", "api", endpoint],
            capture_output=True,
            text=True,
            timeout=TIMEOUT,
            check=False,
        )
        if proc.returncode == 0 and proc.stdout.strip():
            return json.loads(proc.stdout)
        return None
    except (FileNotFoundError, subprocess.TimeoutExpired, json.JSONDecodeError, OSError):
        return None


def _detect_repo_slug(repo_path):
    """Infer owner/name from local git remote origin if available."""
    try:
        proc = subprocess.run(
            ["git", "-C", str(repo_path), "remote", "get-url", "origin"],
            capture_output=True,
            text=True,
            timeout=5,
            check=False,
        )
        if proc.returncode == 0:
            url = proc.stdout.strip()
            m = re.search(r"github\.com[:/]([^/\s]+/[^/\s]+?)(?:\.git)?$", url)
            if m:
                return m.group(1)
    except (FileNotFoundError, subprocess.TimeoutExpired, OSError):
        pass
    return None


def _detect_pypi_name(repo_path):
    pyproject = Path(repo_path) / "pyproject.toml"
    if not pyproject.is_file():
        return None
    try:
        text = pyproject.read_text(encoding="utf-8", errors="replace")
        m = re.search(r'(?m)^\s*name\s*=\s*["\']([A-Za-z0-9._-]+)["\']', text)
        return m.group(1) if m else None
    except OSError:
        return None


def fetch_github_pulse(repo_slug, offline=False):
    """Fetch public repo stats + authenticated traffic (views, clones, referrers)."""
    result = {
        "repo": repo_slug,
        "available": False,
        "stars": 0,
        "forks": 0,
        "watchers": 0,
        "open_issues": 0,
        "topics": [],
        "homepage": "",
        "pushed_at": "",
        "views_14d": None,
        "unique_views_14d": None,
        "latest_day_views": None,
        "clones_14d": None,
        "unique_clones_14d": None,
        "referrers": [],
        "errors": [],
    }
    if offline or not repo_slug:
        if not repo_slug:
            result["errors"].append("No GitHub repo slug provided or detected.")
        return result

    meta = _run_gh_json(f"repos/{repo_slug}")
    if meta is None:
        try:
            meta = _http_get_json(f"https://api.github.com/repos/{repo_slug}")
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError) as exc:
            result["errors"].append(f"GitHub repo fetch failed: {exc}")
            return result

    result["available"] = True
    result["stars"] = int(meta.get("stargazers_count", 0))
    result["forks"] = int(meta.get("forks_count", 0))
    result["watchers"] = int(meta.get("subscribers_count", 0))
    result["open_issues"] = int(meta.get("open_issues_count", 0))
    result["topics"] = list(meta.get("topics") or [])
    result["homepage"] = meta.get("homepage") or ""
    result["pushed_at"] = meta.get("pushed_at") or ""

    views = _run_gh_json(f"repos/{repo_slug}/traffic/views")
    if isinstance(views, dict):
        result["views_14d"] = int(views.get("count", 0))
        result["unique_views_14d"] = int(views.get("uniques", 0))
        daily = views.get("views") or []
        if daily:
            result["latest_day_views"] = int(daily[-1].get("count", 0))

    clones = _run_gh_json(f"repos/{repo_slug}/traffic/clones")
    if isinstance(clones, dict):
        result["clones_14d"] = int(clones.get("count", 0))
        result["unique_clones_14d"] = int(clones.get("uniques", 0))

    refs = _run_gh_json(f"repos/{repo_slug}/traffic/popular/referrers")
    if isinstance(refs, list):
        result["referrers"] = [
            {
                "referrer": r.get("referrer", ""),
                "count": int(r.get("count", 0)),
                "uniques": int(r.get("uniques", 0)),
            }
            for r in refs
        ]

    return result


def fetch_pypi_pulse(package_name, offline=False):
    result = {
        "package": package_name,
        "available": False,
        "last_day": 0,
        "last_week": 0,
        "last_month": 0,
        "errors": [],
    }
    if offline or not package_name:
        return result
    url = f"https://pypistats.org/api/packages/{urllib.parse.quote(package_name.lower())}/recent"
    try:
        data = _http_get_json(url)
        inner = data.get("data") or {}
        result["available"] = True
        result["last_day"] = int(inner.get("last_day", 0))
        result["last_week"] = int(inner.get("last_week", 0))
        result["last_month"] = int(inner.get("last_month", 0))
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError) as exc:
        result["errors"].append(f"PyPI stats fetch failed: {exc}")
    return result


def _parse_iso_ts(ts_str):
    if not ts_str:
        return None
    s = ts_str.strip()
    if s.endswith("Z"):
        s = s[:-1] + "+00:00"
    try:
        return datetime.datetime.fromisoformat(s)
    except ValueError:
        return None


def analyze_social_log(posts):
    """Diagnose real social post traction: burst throttling, engagement rate, test-bucket stall."""
    if not posts:
        return {
            "post_count": 0,
            "avg_views": 0.0,
            "avg_engagement_rate_pct": 0.0,
            "burst_dumps": [],
            "stalled_posts": [],
            "breakout_posts": [],
        }

    views_list = []
    eng_rates = []
    stalled = []
    breakouts = []
    dated = []

    for p in posts:
        views = int(p.get("views", 0))
        likes = int(p.get("likes", 0))
        comments = int(p.get("comments", 0))
        shares = int(p.get("shares", 0))
        saves = int(p.get("saves", 0))
        views_list.append(views)
        interactions = likes + comments + shares + saves
        rate = (interactions / views * 100.0) if views > 0 else 0.0
        eng_rates.append(rate)

        label = p.get("id") or p.get("title") or p.get("url") or "post"
        if 50 <= views <= 250 and (comments + shares + saves) == 0 and rate < 2.0:
            stalled.append({"post": label, "views": views, "likes": likes, "comments": comments, "shares": shares})
        if views >= 1000:
            breakouts.append({"post": label, "views": views, "engagement_rate_pct": round(rate, 2)})

        dt = _parse_iso_ts(p.get("posted_at"))
        if dt is not None:
            dated.append((dt, label))

    dated.sort(key=lambda x: x[0])
    bursts = []
    for i in range(1, len(dated)):
        gap_hours = (dated[i][0] - dated[i - 1][0]).total_seconds() / 3600.0
        if gap_hours < 18.0:
            bursts.append({
                "prev": dated[i - 1][1],
                "curr": dated[i][1],
                "gap_hours": round(gap_hours, 2),
            })

    return {
        "post_count": len(posts),
        "avg_views": round(sum(views_list) / len(views_list), 1),
        "avg_engagement_rate_pct": round(sum(eng_rates) / len(eng_rates), 2),
        "burst_dumps": bursts,
        "stalled_posts": stalled,
        "breakout_posts": breakouts,
    }


def diagnose_funnel(github_data, pypi_data=None, social_analysis=None):
    """Produce brutally honest funnel diagnostics grounded in real numbers."""
    findings = []

    stars = github_data.get("stars", 0)
    uviews = github_data.get("unique_views_14d")
    uclones = github_data.get("unique_clones_14d")
    latest_views = github_data.get("latest_day_views")
    refs = github_data.get("referrers") or []

    external_refs = [r for r in refs if r.get("referrer", "").lower() not in ("github.com", "")]
    if github_data.get("available"):
        if uviews is not None:
            if uviews < 50:
                findings.append({
                    "severity": "P0",
                    "code": "LOW_HUMAN_TRAFFIC",
                    "message": f"Only {uviews} unique GitHub visitors in 14 days. Polishing README/scores will not grow a repo nobody visits — shift to external distribution.",
                })
            if latest_views == 0 and (github_data.get("views_14d") or 0) > 0:
                findings.append({
                    "severity": "P1",
                    "code": "TRAFFIC_CLIFF",
                    "message": "Latest day recorded 0 GitHub views after an earlier spike. Traffic is one-off, not compounding.",
                })
            if uviews > 0:
                conv = stars / uviews * 100.0
                if uviews >= 25 and conv < 5.0:
                    findings.append({
                        "severity": "P1",
                        "code": "LOW_STAR_CONVERSION",
                        "message": f"Star conversion is {conv:.1f}% ({stars} stars / {uviews} unique visitors). Check above-the-fold proof & 60s quickstart.",
                    })
        if not external_refs and github_data.get("views_14d") is not None:
            findings.append({
                "severity": "P0",
                "code": "ZERO_EXTERNAL_REFERRERS",
                "message": "0 non-GitHub referrers in the last 14 days. Social/community links are not driving clicks to GitHub.",
            })
        if uclones is not None and uviews is not None and uclones > max(20, uviews * 2):
            findings.append({
                "severity": "INFO",
                "code": "CLONE_BOT_NOISE",
                "message": f"{uclones} unique clones vs {uviews} unique views — most clones are automated GitHub scrapers/mirrors, not human users.",
            })

    if pypi_data and pypi_data.get("available"):
        wk = pypi_data.get("last_week", 0)
        if wk > 0 and (uviews is None or wk > max(100, (uviews or 0) * 5)):
            findings.append({
                "severity": "INFO",
                "code": "PYPI_MIRROR_NOISE",
                "message": f"PyPI reports {wk} weekly downloads, but new releases routinely get 100-300 automated mirror/scanner pulls. Do not count raw PyPI hits as active users.",
            })

    if social_analysis and social_analysis.get("post_count", 0) > 0:
        if social_analysis.get("burst_dumps"):
            n_bursts = len(social_analysis["burst_dumps"])
            findings.append({
                "severity": "P0",
                "code": "BURST_POST_THROTTLE",
                "message": f"Detected {n_bursts} back-to-back post burst(s) (<18h apart). Posting multiple Reels in one sitting splits reach and triggers platform throttling. Cap at 1 Reel/day.",
            })
        stalled = social_analysis.get("stalled_posts") or []
        if len(stalled) >= 2:
            findings.append({
                "severity": "P0",
                "code": "TEST_BUCKET_STALL",
                "message": f"{len(stalled)} posts are trapped in the ~100-250 view test bucket with 0 comments/shares. Viewers recognize an ad and swipe — drop product pitches from videos and lead with pure dev humor/pain.",
            })

    if not findings:
        findings.append({
            "severity": "OK",
            "code": "HEALTHY_SIGNAL",
            "message": "No critical funnel blockers detected from available telemetry.",
        })

    # Honest status verdict based on REAL external traction, never regex scores
    p0_count = sum(1 for f in findings if f["severity"] == "P0")
    if p0_count > 0:
        verdict = "DISTRIBUTION BLOCKED"
    elif any(f["severity"] == "P1" for f in findings):
        verdict = "NEEDS FUNNEL FIX"
    else:
        verdict = "TRACTION ACTIVE"

    return {
        "verdict": verdict,
        "p0_count": p0_count,
        "external_referrers": external_refs,
        "findings": findings,
    }


def _load_last_snapshot(history_path):
    if not history_path.is_file():
        return None
    try:
        lines = [ln.strip() for ln in history_path.read_text(encoding="utf-8").splitlines() if ln.strip()]
        if not lines:
            return None
        return json.loads(lines[-1])
    except (OSError, json.JSONDecodeError):
        return None


def compute_delta(current, previous):
    if not previous:
        return None
    prev_gh = previous.get("github") or {}
    curr_gh = current.get("github") or {}
    delta = {
        "since": previous.get("timestamp"),
        "stars_delta": curr_gh.get("stars", 0) - prev_gh.get("stars", 0),
        "forks_delta": curr_gh.get("forks", 0) - prev_gh.get("forks", 0),
    }
    if curr_gh.get("unique_views_14d") is not None and prev_gh.get("unique_views_14d") is not None:
        delta["unique_views_14d_delta"] = curr_gh["unique_views_14d"] - prev_gh["unique_views_14d"]
    return delta


def run_pulse(repo_slug=None, repo_path=".", pypi_package=None, social_log_path=None, offline=False, save=False):
    root = Path(repo_path).resolve()
    slug = repo_slug or _detect_repo_slug(root)
    pkg = pypi_package or _detect_pypi_name(root)

    gh = fetch_github_pulse(slug, offline=offline)
    pypi = fetch_pypi_pulse(pkg, offline=offline) if pkg else None

    posts = []
    if social_log_path:
        lp = Path(social_log_path)
        if lp.is_file():
            raw = json.loads(lp.read_text(encoding="utf-8"))
            posts = raw if isinstance(raw, list) else raw.get("posts", [])
    social = analyze_social_log(posts) if posts else None

    diagnosis = diagnose_funnel(gh, pypi, social)
    snapshot = {
        "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "github": gh,
        "pypi": pypi,
        "social": social,
        "diagnosis": diagnosis,
    }

    history_path = root / ".catflooded" / "pulse_history.jsonl"
    prev = _load_last_snapshot(history_path)
    snapshot["delta"] = compute_delta(snapshot, prev)

    if save:
        history_path.parent.mkdir(parents=True, exist_ok=True)
        with history_path.open("a", encoding="utf-8") as fh:
            fh.write(json.dumps(snapshot, separators=(",", ":")) + "\n")
        snapshot["saved_to"] = str(history_path)

    return snapshot


def format_markdown(report):
    gh = report.get("github") or {}
    pypi = report.get("pypi")
    social = report.get("social")
    diag = report.get("diagnosis") or {}

    lines = [
        f"# Catflooded Traction Pulse — `{gh.get('repo') or 'unknown'}`",
        f"**Status:** `{diag.get('verdict', 'UNKNOWN')}` | **P0 Blockers:** `{diag.get('p0_count', 0)}`",
        "",
        "## GitHub (Real Signals)",
        f"- **Stars:** `{gh.get('stars', 0)}` | **Forks:** `{gh.get('forks', 0)}` | **Open Issues:** `{gh.get('open_issues', 0)}`",
    ]
    if gh.get("views_14d") is not None:
        lines.append(
            f"- **14d Views:** `{gh['views_14d']}` (`{gh['unique_views_14d']}` unique) | **Latest Day:** `{gh.get('latest_day_views', 0)}`"
        )
    if gh.get("clones_14d") is not None:
        lines.append(
            f"- **14d Clones:** `{gh['clones_14d']}` (`{gh['unique_clones_14d']}` unique — includes automated mirrors/bots)"
        )
    ext_refs = diag.get("external_referrers") or []
    if ext_refs:
        ref_str = ", ".join(f"{r['referrer']} ({r['uniques']}u)" for r in ext_refs[:5])
        lines.append(f"- **External Referrers:** {ref_str}")
    else:
        lines.append("- **External Referrers:** `0` (no external traffic converting to GitHub)")

    if pypi and pypi.get("available"):
        lines.extend([
            "",
            f"## PyPI (`{pypi['package']}`)",
            f"- **Last Day:** `{pypi['last_day']}` | **Last Week:** `{pypi['last_week']}` | **Last Month:** `{pypi['last_month']}` *(includes mirror/bot baseline)*",
        ])

    if social and social.get("post_count", 0) > 0:
        lines.extend([
            "",
            "## Social Performance",
            f"- **Posts Logged:** `{social['post_count']}` | **Avg Views:** `{social['avg_views']}` | **Avg Engagement:** `{social['avg_engagement_rate_pct']}%`",
            f"- **Burst Dumps (<18h):** `{len(social['burst_dumps'])}` | **Test-Bucket Stalls:** `{len(social['stalled_posts'])}` | **Breakouts (1k+):** `{len(social['breakout_posts'])}`",
        ])

    delta = report.get("delta")
    if delta:
        lines.extend([
            "",
            f"## Delta Since `{delta.get('since', '')[:19]}`",
            f"- **Stars:** `{delta['stars_delta']:+d}` | **Forks:** `{delta['forks_delta']:+d}`",
        ])

    lines.extend(["", "## Honest Funnel Diagnosis"])
    for f in diag.get("findings", []):
        lines.append(f"- **[{f['severity']}] `{f['code']}`:** {f['message']}")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Pull real GitHub, PyPI, and social traction telemetry (no vanity scores).")
    parser.add_argument("path", nargs="?", default=".", help="Local repo path (default: current directory)")
    parser.add_argument("--repo", help="GitHub owner/repo slug (auto-detected from git origin if omitted)")
    parser.add_argument("--pypi", help="PyPI package name (auto-detected from pyproject.toml if omitted)")
    parser.add_argument("--social-log", help="JSON file of recent social posts with views/likes/comments/shares/posted_at")
    parser.add_argument("--offline", action="store_true", help="Skip live network calls")
    parser.add_argument("--save", action="store_true", help="Append snapshot to .catflooded/pulse_history.jsonl")
    parser.add_argument("--json", action="store_true", help="Output JSON")
    args = parser.parse_args()

    rep = run_pulse(
        repo_slug=args.repo,
        repo_path=args.path,
        pypi_package=args.pypi,
        social_log_path=args.social_log,
        offline=args.offline,
        save=args.save,
    )
    if args.json:
        print(json.dumps(rep, indent=2))
    else:
        print(format_markdown(rep))


if __name__ == "__main__":
    main()
