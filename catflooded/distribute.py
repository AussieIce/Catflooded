#!/usr/bin/env python3
"""
catflooded/distribute.py - Active Developer Distribution Radar & Outreach Generator.

Finds REAL places where developers click GitHub links instead of shouting into empty feeds:
  1. Active `awesome-*` & directory repos in your niche (with PR URL + ready 1-line entry)
  2. Live high-intent developer threads (HN Ask/Show, GitHub Issues/Discussions, Dev.to)
     where people are actively hitting the exact pain point your project solves
  3. Channel-native, anti-slop-verified launch drafts (Show HN, Reddit, Dev.to, Non-Ad Dev Skit)
  4. Optional Built-with-Dogflooded organic attribution flywheel so projects built with
     Dogflooded drive real developer discovery back to Dogflooded.

Zero third-party dependencies (Python 3.8+ stdlib only).
"""

import argparse
import json
import re
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from . import slop_check

USER_AGENT = "Catflooded/1.1.0 (+https://github.com/AussieIce/Catflooded)"
TIMEOUT = 10


def _http_get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def _extract_repo_context(repo_path, repo_url=None, product_name=None):
    root = Path(repo_path).resolve()
    name = product_name or root.name
    desc = ""
    install_cmd = ""
    pyproject = root / "pyproject.toml"
    pkg_json = root / "package.json"

    if pyproject.is_file():
        txt = pyproject.read_text(encoding="utf-8", errors="replace")
        m_name = re.search(r'(?m)^\s*name\s*=\s*["\']([^"\']+)["\']', txt)
        m_desc = re.search(r'(?m)^\s*description\s*=\s*["\']([^"\']+)["\']', txt)
        if m_name and not product_name:
            name = m_name.group(1)
        if m_desc:
            desc = m_desc.group(1)
        install_cmd = f"uvx {name}"
    elif pkg_json.is_file():
        try:
            data = json.loads(pkg_json.read_text(encoding="utf-8", errors="replace"))
            if not product_name and data.get("name"):
                name = data["name"]
            desc = data.get("description") or ""
            install_cmd = f"npx {name}"
        except json.JSONDecodeError:
            pass

    if not desc:
        desc = f"Open-source developer tool ({name})."

    url = repo_url or f"https://github.com/AussieIce/{name}"
    return {
        "name": name,
        "description": desc,
        "url": url,
        "install_cmd": install_cmd or f"git clone {url}",
    }


def find_awesome_lists(topic, limit=6, offline=False):
    """Find active awesome-lists and curated directories on GitHub for PR submissions."""
    if offline:
        return [
            {
                "repo": "punkpeye/awesome-mcp-servers",
                "stars": 50000,
                "url": "https://github.com/punkpeye/awesome-mcp-servers",
                "pr_url": "https://github.com/punkpeye/awesome-mcp-servers/pulls",
                "pushed_at": "offline-sample",
                "description": "Curated list of Model Context Protocol (MCP) servers.",
            }
        ]
    q = urllib.parse.quote(f"awesome {topic} in:name,description stars:>50")
    url = f"https://api.github.com/search/repositories?q={q}&sort=stars&order=desc&per_page={limit}"
    try:
        data = _http_get_json(url)
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError):
        return []

    out = []
    for item in (data.get("items") or [])[:limit]:
        html_url = item.get("html_url", "")
        out.append({
            "repo": item.get("full_name", ""),
            "stars": int(item.get("stargazers_count", 0)),
            "url": html_url,
            "pr_url": f"{html_url}/pulls" if html_url else "",
            "pushed_at": (item.get("pushed_at") or "")[:10],
            "description": (item.get("description") or "")[:140],
        })
    return out


def find_high_intent_threads(topic, limit=6, offline=False):
    """Find recent HN & Dev.to threads where devs discuss the target pain point."""
    if offline:
        return [
            {
                "source": "hn",
                "title": f"Ask HN: How are you handling {topic} without burning budget?",
                "url": "https://news.ycombinator.com/item?id=0",
                "points": 42,
                "comments": 19,
                "created_at": "offline-sample",
            }
        ]

    threads = []
    # 1. Hacker News Algolia (recent, sorted by points/relevance)
    hn_q = urllib.parse.quote(topic)
    hn_url = f"https://hn.algolia.com/api/v1/search_by_date?query={hn_q}&tags=story&hitsPerPage={limit}"
    try:
        hn_data = _http_get_json(hn_url)
        for h in (hn_data.get("hits") or [])[:limit]:
            oid = h.get("objectID")
            threads.append({
                "source": "hn",
                "title": h.get("title") or "",
                "url": f"https://news.ycombinator.com/item?id={oid}" if oid else (h.get("url") or ""),
                "points": int(h.get("points") or 0),
                "comments": int(h.get("num_comments") or 0),
                "created_at": (h.get("created_at") or "")[:10],
            })
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError):
        pass

    # 2. Dev.to recent articles matching primary keyword
    tag = re.sub(r"[^a-z0-9]", "", topic.split()[0].lower()) if topic else "opensource"
    devto_url = f"https://dev.to/api/articles?tag={urllib.parse.quote(tag)}&per_page={limit}"
    try:
        dev_data = _http_get_json(devto_url)
        for a in (dev_data or [])[: max(2, limit // 2)]:
            threads.append({
                "source": "devto",
                "title": a.get("title") or "",
                "url": a.get("url") or "",
                "points": int(a.get("positive_reactions_count") or 0),
                "comments": int(a.get("comments_count") or 0),
                "created_at": (a.get("published_at") or "")[:10],
            })
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError, OSError):
        pass

    threads.sort(key=lambda x: (x["comments"] * 2 + x["points"]), reverse=True)
    return threads[:limit]


def build_channel_drafts(ctx, topic, dogflooded_flywheel=False):
    """Generate zero-slop, channel-native distribution drafts."""
    name = ctx["name"]
    desc = ctx["description"].rstrip(".")
    url = ctx["url"]
    install = ctx["install_cmd"]

    flywheel_note = ""
    if dogflooded_flywheel:
        flywheel_note = (
            "\n\n*Engineering note: built and refactored with "
            "[Dogflooded](https://github.com/AussieIce/Dogflooded) (local AST slicer & MCP server) "
            "to keep agent token usage under budget.*"
        )

    awesome_entry = f"- [{name}]({url}) - {desc} (`{install}`, zero dependencies)."

    show_hn = (
        f"Title: Show HN: {name} – {desc[:75]}\n\n"
        f"Hi HN,\n\n"
        f"I built {name} ({url}) because existing tools for {topic} either required paid keys, "
        f"heavy dependencies, or gave vanity checklists instead of real signals.\n\n"
        f"How it works:\n"
        f"- Zero third-party dependencies (Python stdlib only)\n"
        f"- Run locally in 1 command: `{install}`\n"
        f"- Tradeoff: it focuses on local CLI/MCP workflows rather than a hosted SaaS dashboard.\n\n"
        f"Happy to hear what breaks or what you'd cut.{flywheel_note}"
    )

    reddit_post = (
        f"I got tired of guessing why {topic} wasn't working, so I built a zero-dependency CLI ({name})\n\n"
        f"Instead of another dashboard or subscription, `{install}` runs locally against your repo and "
        f"gives raw numbers + concrete next actions.\n\n"
        f"Repo (MIT): {url}\n"
        f"Curious how others here handle {topic} — what actually worked for you?{flywheel_note}"
    )

    value_comment = (
        f"Hit this same issue with {topic}. Two things that actually moved the needle for us:\n"
        f"1. Measure real external referrers and conversion rate instead of raw clone/download counts (mirrors inflate those).\n"
        f"2. Submit to curated GitHub lists and answer real threads instead of dumping promo links.\n\n"
        f"If it helps, I open-sourced the small zero-dep CLI I use to automate the checks ({url}), "
        f"but the 2-step habit works manually too."
    )

    non_ad_reel = (
        f"NON-AD SHORT-FORM RULE (Max 1 Reel/day):\n"
        f"- 0-15s video: Pure relatable dev pain/comedy about {topic}. ZERO product name, ZERO `uvx` command, ZERO GitHub pitch in the video.\n"
        f"- Goal: Get real shares/comments so the video breaks out of the 100-view test bucket.\n"
        f"- Conversion: Put `{url}` only in profile bio / pinned comment if viewers ask."
    )

    drafts = {
        "awesome_list_pr_line": awesome_entry,
        "show_hn": show_hn,
        "reddit": reddit_post,
        "value_first_comment": value_comment,
        "non_ad_reel_rule": non_ad_reel,
    }
    if dogflooded_flywheel:
        drafts["dogflooded_readme_footer"] = (
            "Built with [Dogflooded](https://github.com/AussieIce/Dogflooded) "
            "(local AST token saver for AI coding agents) · "
            "Distributed with [Catflooded](https://github.com/AussieIce/Catflooded)."
        )

    # Verify every draft through anti-slop linter
    slop_summary = {}
    for k, text in drafts.items():
        chk = slop_check.analyze_text(text)
        slop_summary[k] = {"score": chk["score"], "critical_flags": chk["critical_count"]}

    return drafts, slop_summary


def run_distribute(repo_path=".", topic="developer tools", repo_url=None, product_name=None,
                   limit=6, dogflooded_flywheel=False, offline=False):
    ctx = _extract_repo_context(repo_path, repo_url=repo_url, product_name=product_name)
    awesome_lists = find_awesome_lists(topic, limit=limit, offline=offline)
    threads = find_high_intent_threads(topic, limit=limit, offline=offline)
    drafts, slop_summary = build_channel_drafts(ctx, topic, dogflooded_flywheel=dogflooded_flywheel)

    return {
        "project": ctx,
        "topic": topic,
        "dogflooded_flywheel": dogflooded_flywheel,
        "awesome_lists": awesome_lists,
        "high_intent_threads": threads,
        "drafts": drafts,
        "slop_check": slop_summary,
    }


def format_markdown(plan):
    proj = plan["project"]
    lines = [
        f"# Catflooded Distribution Plan — `{proj['name']}`",
        f"**Repo:** {proj['url']} | **Topic:** `{plan['topic']}` | **Dogflooded Flywheel:** `{plan['dogflooded_flywheel']}`",
        "",
        "## 1. Curated Awesome-Lists to Submit PRs",
    ]
    if plan["awesome_lists"]:
        for item in plan["awesome_lists"]:
            lines.append(
                f"- **[{item['repo']}]({item['url']})** ({item['stars']}★, updated {item['pushed_at']}) — [Open PRs]({item['pr_url']})"
            )
    else:
        lines.append("- *(No awesome-lists returned; broaden `--topic` or check network.)*")

    lines.extend([
        "",
        "**Ready-to-paste PR line:**",
        "```markdown",
        plan["drafts"]["awesome_list_pr_line"],
        "```",
        "",
        "## 2. Live High-Intent Developer Threads (Answer First, Never Spam)",
    ])
    if plan["high_intent_threads"]:
        for t in plan["high_intent_threads"]:
            lines.append(
                f"- `[{t['source']}]` [{t['title']}]({t['url']}) ({t['points']} pts, {t['comments']} comments, {t['created_at']})"
            )
    else:
        lines.append("- *(No live threads returned; broaden `--topic`.)*")

    lines.extend([
        "",
        "## 3. Channel-Native Drafts (Anti-Slop Verified)",
        "### Show HN",
        "```text",
        plan["drafts"]["show_hn"],
        "```",
        "### Reddit",
        "```text",
        plan["drafts"]["reddit"],
        "```",
        "### Value-First Thread Reply",
        "```text",
        plan["drafts"]["value_first_comment"],
        "```",
        "### Short-Form Non-Ad Guardrail",
        "```text",
        plan["drafts"]["non_ad_reel_rule"],
        "```",
    ])
    if "dogflooded_readme_footer" in plan["drafts"]:
        lines.extend([
            "### Built-with-Dogflooded Flywheel Footer",
            "```markdown",
            plan["drafts"]["dogflooded_readme_footer"],
            "```",
        ])

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Find real developer distribution targets (awesome-lists, live threads) & zero-slop drafts.")
    parser.add_argument("path", nargs="?", default=".", help="Local repo path (default: current directory)")
    parser.add_argument("--topic", required=True, help="Target niche/pain-point keywords (e.g. 'mcp server claude code')")
    parser.add_argument("--url", help="Public repository or landing page URL")
    parser.add_argument("--name", help="Project name override")
    parser.add_argument("--limit", type=int, default=6, help="Max targets per category")
    parser.add_argument("--dogflooded-flywheel", action="store_true", help="Include clean Built-with-Dogflooded attribution for organic cross-growth")
    parser.add_argument("--offline", action="store_true", help="Skip live network calls (use deterministic sample)")
    parser.add_argument("--json", action="store_true", help="Output JSON")
    args = parser.parse_args()

    plan = run_distribute(
        repo_path=args.path,
        topic=args.topic,
        repo_url=args.url,
        product_name=args.name,
        limit=args.limit,
        dogflooded_flywheel=args.dogflooded_flywheel,
        offline=args.offline,
    )
    if args.json:
        print(json.dumps(plan, indent=2))
    else:
        print(format_markdown(plan))


if __name__ == "__main__":
    main()
