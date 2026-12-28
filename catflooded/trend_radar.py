#!/usr/bin/env python3
"""
trend_radar.py - Live Trend Radar & Viral Pattern Scanner for Catflooded.

Fetches real-time trending posts and breakout repositories from public,
zero-auth APIs (Hacker News Algolia API, GitHub Search API, Reddit JSON,
Dev.to API), scores momentum, and extracts viral title/hook patterns.

Zero third-party dependencies (Python 3.8+ stdlib only).
"""

import argparse
import datetime
import json
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

USER_AGENT = "Catflooded-TrendRadar/1.0 (+https://github.com/AussieIce/Catflooded)"
TIMEOUT = 10


def http_get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
        return json.loads(resp.read().decode("utf-8", errors="replace"))


def classify_hook_pattern(title):
    t = title.strip()
    tl = t.lower()
    if tl.startswith("show hn:"):
        return "Show HN Launch"
    if re.search(r"\b\d+(?:\.\d+)?\s*(?:%|\+|(?:x|ms|s|k|m)\b)", tl):
        return "Metric / Benchmark Proof"
    if re.match(r"^(how |why |what )", tl):
        return "How/Why Explainer"
    if re.search(r"\b(stop |don't |never |killed |replaced |ditching |vs\.?)\b", tl):
        return "Contrarian / Replacement"
    if re.search(r"\b(i built|we built|open[- ]sourc|introducing|released)\b", tl):
        return "Builder Story / Release"
    if "?" in t:
        return "Curiosity Question"
    return "Direct Statement"


def fetch_hn(topic="", limit=8):
    items = []
    if topic:
        q = urllib.parse.quote(topic)
        url = f"https://hn.algolia.com/api/v1/search_by_date?query={q}&tags=story&numericFilters=points>15&hitsPerPage={limit}"
    else:
        url = f"https://hn.algolia.com/api/v1/search?tags=front_page&hitsPerPage={limit}"
    data = http_get_json(url)
    for hit in data.get("hits", [])[:limit]:
        title = hit.get("title") or ""
        points = int(hit.get("points") or 0)
        comments = int(hit.get("num_comments") or 0)
        obj_id = hit.get("objectID", "")
        url_out = hit.get("url") or f"https://news.ycombinator.com/item?id={obj_id}"
        discussion_ratio = round(comments / max(points, 1), 2)
        items.append({
            "source": "Hacker News",
            "title": title,
            "url": url_out,
            "score": points,
            "comments": comments,
            "discussion_ratio": discussion_ratio,
            "hook_pattern": classify_hook_pattern(title),
        })
    return items


def fetch_github(topic="", limit=8):
    since = (datetime.datetime.utcnow() - datetime.timedelta(days=14)).strftime("%Y-%m-%d")
    q_parts = [f"created:>{since}"]
    if topic:
        q_parts.insert(0, topic)
    q = urllib.parse.quote(" ".join(q_parts))
    url = f"https://api.github.com/search/repositories?q={q}&sort=stars&order=desc&per_page={limit}"
    data = http_get_json(url)
    items = []
    for repo in data.get("items", [])[:limit]:
        desc = repo.get("description") or ""
        full_name = repo.get("full_name") or ""
        title = f"{full_name}: {desc}" if desc else full_name
        stars = int(repo.get("stargazers_count") or 0)
        forks = int(repo.get("forks_count") or 0)
        items.append({
            "source": "GitHub Breakout (14d)",
            "title": title[:140],
            "url": repo.get("html_url") or "",
            "score": stars,
            "comments": forks,
            "discussion_ratio": round(forks / max(stars, 1), 2),
            "hook_pattern": classify_hook_pattern(desc or full_name),
        })
    return items


def fetch_reddit(topic="", subreddit="programming", limit=6):
    sub = re.sub(r"[^A-Za-z0-9_]", "", subreddit) or "programming"
    if topic:
        q = urllib.parse.quote(topic)
        url = f"https://www.reddit.com/r/{sub}/search.json?q={q}&restrict_sr=1&sort=top&t=month&limit={limit}"
    else:
        url = f"https://www.reddit.com/r/{sub}/hot.json?limit={limit}"
    data = http_get_json(url)
    items = []
    for child in data.get("data", {}).get("children", []):
        post = child.get("data", {})
        if post.get("stickied"):
            continue
        title = post.get("title") or ""
        ups = int(post.get("ups") or 0)
        comments = int(post.get("num_comments") or 0)
        permalink = post.get("permalink") or ""
        items.append({
            "source": f"Reddit r/{sub}",
            "title": title[:140],
            "url": f"https://reddit.com{permalink}",
            "score": ups,
            "comments": comments,
            "discussion_ratio": round(comments / max(ups, 1), 2),
            "hook_pattern": classify_hook_pattern(title),
        })
        if len(items) >= limit:
            break
    return items


def fetch_devto(topic="", limit=6):
    url = f"https://dev.to/api/articles?top=7&per_page={limit}"
    if topic:
        tag = re.sub(r"[^a-z0-9]", "", topic.lower().split()[0])
        if tag:
            url += f"&tag={tag}"
    data = http_get_json(url)
    items = []
    for art in data[:limit]:
        title = art.get("title") or ""
        reactions = int(art.get("positive_reactions_count") or 0)
        comments = int(art.get("comments_count") or 0)
        items.append({
            "source": "Dev.to (7d Top)",
            "title": title[:140],
            "url": art.get("url") or "",
            "score": reactions,
            "comments": comments,
            "discussion_ratio": round(comments / max(reactions, 1), 2),
            "hook_pattern": classify_hook_pattern(title),
        })
    return items


def summarize_patterns(items):
    counts = {}
    for it in items:
        pat = it["hook_pattern"]
        counts[pat] = counts.get(pat, 0) + 1
    return sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))


def run_radar(topic="", sources=None, subreddit="programming", limit=6):
    if sources is None:
        sources = ["hn", "github", "devto"]
    all_items = []
    errors = []

    fetchers = {
        "hn": lambda: fetch_hn(topic=topic, limit=limit),
        "github": lambda: fetch_github(topic=topic, limit=limit),
        "reddit": lambda: fetch_reddit(topic=topic, subreddit=subreddit, limit=limit),
        "devto": lambda: fetch_devto(topic=topic, limit=limit),
    }

    for src in sources:
        fn = fetchers.get(src)
        if not fn:
            errors.append(f"Unknown source: {src}")
            continue
        try:
            all_items.extend(fn())
        except (urllib.error.URLError, TimeoutError, ValueError, OSError) as exc:
            errors.append(f"{src}: {exc}")

    return {
        "topic": topic or "(global tech & builder trends)",
        "sources_requested": sources,
        "item_count": len(all_items),
        "top_hook_patterns": summarize_patterns(all_items),
        "items": all_items,
        "errors": errors,
    }


def format_markdown(report):
    lines = [
        f"# Catflooded Trend Radar: `{report['topic']}`",
        f"- **Signals Captured:** {report['item_count']} across `{', '.join(report['sources_requested'])}`",
        "",
        "## Dominant Viral Hook Patterns Right Now",
    ]
    if report["top_hook_patterns"]:
        for pat, cnt in report["top_hook_patterns"][:5]:
            lines.append(f"- **{pat}:** {cnt} trending post(s)")
    else:
        lines.append("- No patterns captured.")

    lines.extend([
        "",
        "## Trending Signals",
        "| Source | Score | Comments/Forks | Hook Pattern | Title |",
        "| :--- | ---: | ---: | :--- | :--- |",
    ])
    for it in report["items"]:
        safe_title = it["title"].replace("|", "\\|")
        lines.append(
            f"| {it['source']} | {it['score']} | {it['comments']} | `{it['hook_pattern']}` | [{safe_title}]({it['url']}) |"
        )

    if report["errors"]:
        lines.extend(["", "## Fetch Warnings"])
        for err in report["errors"]:
            lines.append(f"- `{err}`")

    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Fetch live trends and viral title patterns across HN, GitHub, Reddit, and Dev.to.")
    parser.add_argument("--topic", default="", help="Optional topic/keyword filter (e.g., 'ai agents', 'rust', 'cli').")
    parser.add_argument("--sources", default="hn,github,devto", help="Comma-separated sources: hn,github,reddit,devto")
    parser.add_argument("--subreddit", default="programming", help="Target subreddit when 'reddit' is enabled.")
    parser.add_argument("--limit", type=int, default=6, help="Max items per source (default: 6).")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Output JSON.")
    args = parser.parse_args()

    sources = [s.strip().lower() for s in args.sources.split(",") if s.strip()]
    report = run_radar(topic=args.topic, sources=sources, subreddit=args.subreddit, limit=args.limit)

    if args.as_json:
        print(json.dumps(report, indent=2))
    else:
        print(format_markdown(report))


if __name__ == "__main__":
    main()
