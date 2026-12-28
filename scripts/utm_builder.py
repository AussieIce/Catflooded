#!/usr/bin/env python3
"""
utm_builder.py - Generate consistent UTM-tagged launch URLs across marketing channels.

Zero third-party dependencies (Python 3.8+).
"""

import argparse
import csv
import io
import json
import sys
from urllib.parse import parse_qsl, urlencode, urlparse, urlunparse

DEFAULT_CHANNELS = [
    ("Show HN", "hackernews", "social", "show-hn"),
    ("Reddit", "reddit", "social", "launch-post"),
    ("X / Twitter", "x", "social", "launch-thread"),
    ("LinkedIn", "linkedin", "social", "founder-post"),
    ("Product Hunt", "producthunt", "directory", "launch-day"),
    ("Dev.to / Blog", "devto", "content", "deep-dive"),
    ("Discord / Slack", "community", "social", "showcase"),
    ("Newsletter Pitch", "newsletter", "email", "feature-mention"),
    ("YouTube / Short", "youtube", "video", "demo-description"),
    ("Instagram Bio", "instagram", "social", "bio-link"),
    ("Instagram Story", "instagram", "social", "story-sticker"),
    ("GitHub README", "github", "referral", "readme-cta"),
]


def add_utm(base_url, source, medium, campaign, content=None):
    parsed = urlparse(base_url)
    query = dict(parse_qsl(parsed.query, keep_blank_values=True))
    query["utm_source"] = source
    query["utm_medium"] = medium
    query["utm_campaign"] = campaign
    if content:
        query["utm_content"] = content
    new_query = urlencode(query)
    return urlunparse((
        parsed.scheme or "https",
        parsed.netloc,
        parsed.path,
        parsed.params,
        new_query,
        parsed.fragment,
    ))


def main():
    parser = argparse.ArgumentParser(description="Build consistent UTM-tagged URLs for a launch campaign.")
    parser.add_argument("--url", required=True, help="Destination URL (e.g., https://github.com/user/repo or https://example.com)")
    parser.add_argument("--campaign", required=True, help="Campaign slug (e.g., launch-v1, release-2-0)")
    parser.add_argument(
        "--format",
        choices=("markdown", "csv", "json"),
        default="markdown",
        help="Output format (default: markdown)",
    )
    parser.add_argument(
        "--extra",
        action="append",
        default=[],
        help="Add custom channel as 'Label:source:medium:content' (repeatable).",
    )
    args = parser.parse_args()

    channels = list(DEFAULT_CHANNELS)
    for item in args.extra:
        parts = item.split(":")
        if len(parts) < 3:
            print(f"Error: --extra must be 'Label:source:medium[:content]', got: {item}", file=sys.stderr)
            sys.exit(2)
        label = parts[0].strip()
        source = parts[1].strip()
        medium = parts[2].strip()
        content = parts[3].strip() if len(parts) > 3 else ""
        channels.append((label, source, medium, content))

    rows = []
    for label, source, medium, content in channels:
        rows.append({
            "channel": label,
            "utm_source": source,
            "utm_medium": medium,
            "utm_campaign": args.campaign,
            "utm_content": content,
            "url": add_utm(args.url, source, medium, args.campaign, content),
        })

    if args.format == "json":
        print(json.dumps(rows, indent=2))
    elif args.format == "csv":
        buf = io.StringIO()
        writer = csv.DictWriter(
            buf,
            fieldnames=["channel", "utm_source", "utm_medium", "utm_campaign", "utm_content", "url"],
        )
        writer.writeheader()
        writer.writerows(rows)
        print(buf.getvalue().strip())
    else:
        print(f"# UTM Tracking Links (`{args.campaign}`)\n")
        print("| Channel | Source / Medium | Tagged URL |")
        print("| :--- | :--- | :--- |")
        for r in rows:
            print(f"| {r['channel']} | `{r['utm_source']}` / `{r['utm_medium']}` | {r['url']} |")


if __name__ == "__main__":
    main()
