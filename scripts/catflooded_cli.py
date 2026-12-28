#!/usr/bin/env python3
"""
catflooded_cli.py - Unified CLI for Catflooded:
  - audit        : 100-point GitHub repo marketing readiness audit
  - trends       : Live trend radar across HN, GitHub, Reddit, and Dev.to
  - deconstruct  : Reverse-engineer why a post goes viral + Instagram blueprint
  - slop         : Anti-slop & AI-cliche copy linter
  - utm          : Consistent UTM campaign link generator (incl. Instagram & GitHub)

Zero third-party dependencies (Python 3.8+ stdlib only).
"""

import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import audit_repo_marketing
import slop_check
import trend_radar
import utm_builder
import viral_deconstructor

COMMANDS = {
    "audit": (audit_repo_marketing.main, "100-point GitHub repo marketing readiness audit"),
    "trends": (trend_radar.main, "Fetch live trending posts & viral hook patterns (HN, GitHub, Reddit, Dev.to)"),
    "deconstruct": (viral_deconstructor.main, "Reverse-engineer why a post goes viral + generate reusable blueprint"),
    "slop": (slop_check.main, "Lint README, landing page, or social copy for AI slop & hype"),
    "utm": (utm_builder.main, "Generate consistent UTM tracking links across all channels"),
}


def print_help():
    print("Catflooded CLI — Zero-dependency Growth, Trend Radar & Viral Launch Engine\n")
    print("Usage: catflooded <command> [options]\n")
    print("Commands:")
    for name, (_, desc) in COMMANDS.items():
        print(f"  {name:<14} {desc}")
    print("\nRun `catflooded <command> --help` for command-specific flags.")


def main():
    if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help", "help"):
        print_help()
        sys.exit(0)

    cmd = sys.argv[1].lower()
    if cmd not in COMMANDS:
        print(f"Unknown command: {cmd}\n", file=sys.stderr)
        print_help()
        sys.exit(2)

    fn, _ = COMMANDS[cmd]
    sys.argv = [f"catflooded {cmd}"] + sys.argv[2:]
    fn()


if __name__ == "__main__":
    main()
