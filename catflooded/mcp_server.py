#!/usr/bin/env python3
"""
catflooded/mcp_server.py - Zero-dependency stdio JSON-RPC 2.0 MCP server for Catflooded.

Exposes 5 growth-operator tools directly inside Antigravity / Claude Code / Cursor / Codex:
  - cat_pulse      : Real GitHub, PyPI & social traction telemetry + honest funnel diagnosis
  - cat_distribute : Live awesome-list & high-intent developer thread finder + zero-slop drafts
  - cat_audit      : 100-point GitHub repo conversion audit
  - cat_slop       : Anti-slop & AI-cliche copy linter
  - cat_reel       : Reel script hygiene + real post-publish performance & cadence grader
"""

import json
import sys
from pathlib import Path

from . import (
    __version__,
    audit_repo_marketing,
    distribute,
    pulse,
    reel_optimizer,
    slop_check,
)

SERVER_INFO = {
    "name": "catflooded",
    "version": __version__,
}

TOOLS = [
    {
        "name": "cat_pulse",
        "description": "Pull real GitHub traffic/stars/referrers, PyPI downloads (with bot-noise warnings), and social cadence/engagement diagnosis.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Local repo path (default '.')."},
                "repo": {"type": "string", "description": "GitHub owner/repo slug."},
                "pypi": {"type": "string", "description": "PyPI package name."},
                "social_log": {"type": "string", "description": "Path to JSON log of recent social posts."},
                "offline": {"type": "boolean", "description": "Skip live network calls."},
                "save": {"type": "boolean", "description": "Save snapshot to .catflooded/pulse_history.jsonl."},
            },
        },
    },
    {
        "name": "cat_distribute",
        "description": "Find active awesome-lists & live high-intent developer threads (HN, Dev.to) and generate zero-slop channel drafts + optional Built-with-Dogflooded flywheel.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Local repo path (default '.')."},
                "topic": {"type": "string", "description": "Target niche or pain-point keywords."},
                "url": {"type": "string", "description": "Public repo or site URL."},
                "name": {"type": "string", "description": "Project name override."},
                "limit": {"type": "integer", "description": "Max targets per category (default 6)."},
                "dogflooded_flywheel": {"type": "boolean", "description": "Include clean Built-with-Dogflooded organic attribution."},
                "offline": {"type": "boolean", "description": "Skip live network calls."},
            },
            "required": ["topic"],
        },
    },
    {
        "name": "cat_audit",
        "description": "Run the 100-point GitHub repo conversion readiness audit (README, quickstart, proof visual, links, license).",
        "inputSchema": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Local repo path."},
            },
            "required": ["path"],
        },
    },
    {
        "name": "cat_slop",
        "description": "Lint README, landing page, or social copy for AI slop, hype verbs, and unbacked claims.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "Raw text to lint."},
                "path": {"type": "string", "description": "File path to lint (if text omitted)."},
            },
        },
    },
    {
        "name": "cat_reel",
        "description": "Grade real post-publish Reel performance (views/engagement/cadence) or check script hygiene.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "actual_views": {"type": "integer", "description": "Real views achieved (switches to real-performance grader)."},
                "actual_likes": {"type": "integer"},
                "actual_comments": {"type": "integer"},
                "actual_shares": {"type": "integer"},
                "actual_saves": {"type": "integer"},
                "hours_since_prev": {"type": "number", "description": "Hours since previous Reel was posted."},
                "spec": {"type": "object", "description": "Reel storyboard JSON spec for script hygiene check."},
            },
        },
    },
]


def dispatch_tool(name, args):
    args = args or {}
    if name == "cat_pulse":
        rep = pulse.run_pulse(
            repo_slug=args.get("repo"),
            repo_path=args.get("path", "."),
            pypi_package=args.get("pypi"),
            social_log_path=args.get("social_log"),
            offline=bool(args.get("offline", False)),
            save=bool(args.get("save", False)),
        )
        return pulse.format_markdown(rep)

    if name == "cat_distribute":
        plan = distribute.run_distribute(
            repo_path=args.get("path", "."),
            topic=args.get("topic", "developer tools"),
            repo_url=args.get("url"),
            product_name=args.get("name"),
            limit=int(args.get("limit", 6)),
            dogflooded_flywheel=bool(args.get("dogflooded_flywheel", False)),
            offline=bool(args.get("offline", False)),
        )
        return distribute.format_markdown(plan)

    if name == "cat_audit":
        rep = audit_repo_marketing.audit_repo(args.get("path", "."))
        return json.dumps(rep, indent=2)

    if name == "cat_slop":
        txt = args.get("text")
        if txt is None and args.get("path"):
            txt = Path(args["path"]).read_text(encoding="utf-8", errors="replace")
        if txt is None:
            raise ValueError("Provide either 'text' or 'path'.")
        rep = slop_check.analyze_text(txt)
        return json.dumps(rep, indent=2)

    if name == "cat_reel":
        if args.get("actual_views") is not None:
            perf = reel_optimizer.evaluate_real_performance(
                views=args["actual_views"],
                likes=args.get("actual_likes", 0),
                comments=args.get("actual_comments", 0),
                shares=args.get("actual_shares", 0),
                saves=args.get("actual_saves", 0),
                hours_since_prev_post=args.get("hours_since_prev"),
            )
            return json.dumps(perf, indent=2)
        if args.get("spec"):
            rep = reel_optimizer.score_reel_spec(args["spec"])
            return reel_optimizer.format_markdown(rep)
        raise ValueError("Provide 'actual_views' (preferred) or 'spec'.")

    raise ValueError(f"Unknown tool: {name}")


def handle_request(req):
    method = req.get("method")
    req_id = req.get("id")
    params = req.get("params") or {}

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": SERVER_INFO,
            },
        }
    if method == "notifications/initialized":
        return None
    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}
    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}
    if method == "tools/call":
        tname = params.get("name")
        targs = params.get("arguments") or {}
        try:
            text = dispatch_tool(tname, targs)
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"content": [{"type": "text", "text": text}]},
            }
        except Exception as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"content": [{"type": "text", "text": f"Error: {exc}"}], "isError": True},
            }

    if req_id is not None:
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "error": {"code": -32601, "message": f"Method not found: {method}"},
        }
    return None


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError:
            continue
        resp = handle_request(req)
        if resp is not None:
            sys.stdout.write(json.dumps(resp) + "\n")
            sys.stdout.flush()


if __name__ == "__main__":
    main()
