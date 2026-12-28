#!/usr/bin/env python3
"""
audit_repo_marketing.py - Deterministic 100-point GitHub repo marketing auditor.

Inspects a local repository's README, visual proof assets, quickstart friction,
comparisons, links, community trust files, package metadata, and AI-slop score.
Zero third-party dependencies (Python 3.8+).
"""

import argparse
import json
import re
import sys
from pathlib import Path

try:
    from . import slop_check
except ImportError:
    SCRIPT_DIR = Path(__file__).resolve().parent
    if str(SCRIPT_DIR) not in sys.path:
        sys.path.insert(0, str(SCRIPT_DIR))
    import slop_check  # noqa: E402


IMG_MD_RE = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")
IMG_HTML_RE = re.compile(r"<(?:img|video|source)[^>]+src=[\"']([^\"']+)[\"']", re.IGNORECASE)
LINK_MD_RE = re.compile(r"(?<!!)\[[^\]]+\]\(([^)]+)\)")
BADGE_HOST_RE = re.compile(
    r"(shields\.io|badgen\.net|badge\.fury\.io|codecov\.io|coveralls\.io|github\.com/.*/badge\.svg|github\.com/.*/workflows/)",
    re.IGNORECASE,
)


def find_readme(repo_root):
    for name in ("README.md", "readme.md", "Readme.md", "README.MD"):
        candidate = repo_root / name
        if candidate.is_file():
            return candidate
    return None


def inspect_package_metadata(repo_root):
    meta = {"manifest": None, "has_description": False, "has_keywords": False, "has_homepage": False}
    pkg_json = repo_root / "package.json"
    if pkg_json.is_file():
        meta["manifest"] = "package.json"
        try:
            data = json.loads(pkg_json.read_text(encoding="utf-8", errors="replace"))
            meta["has_description"] = bool(str(data.get("description", "")).strip())
            meta["has_keywords"] = bool(data.get("keywords"))
            meta["has_homepage"] = bool(data.get("homepage") or data.get("repository"))
        except Exception:
            pass
        return meta

    pyproject = repo_root / "pyproject.toml"
    if pyproject.is_file():
        meta["manifest"] = "pyproject.toml"
        text = pyproject.read_text(encoding="utf-8", errors="replace")
        meta["has_description"] = bool(re.search(r"^\s*description\s*=", text, re.MULTILINE))
        meta["has_keywords"] = bool(re.search(r"^\s*keywords\s*=", text, re.MULTILINE))
        meta["has_homepage"] = bool(re.search(r"(homepage|repository|url)\s*=", text, re.IGNORECASE))
        return meta

    cargo = repo_root / "Cargo.toml"
    if cargo.is_file():
        meta["manifest"] = "Cargo.toml"
        text = cargo.read_text(encoding="utf-8", errors="replace")
        meta["has_description"] = bool(re.search(r"^\s*description\s*=", text, re.MULTILINE))
        meta["has_keywords"] = bool(re.search(r"^\s*keywords\s*=", text, re.MULTILINE))
        meta["has_homepage"] = bool(re.search(r"^\s*(homepage|repository)\s*=", text, re.MULTILINE))
        return meta

    return meta


def check_broken_relative_links(repo_root, readme_text):
    broken = []
    targets = IMG_MD_RE.findall(readme_text) + IMG_HTML_RE.findall(readme_text) + LINK_MD_RE.findall(readme_text)
    for raw in targets:
        target = raw.strip().split()[0].strip("<>")
        if not target or target.startswith(("#", "http://", "https://", "mailto:", "data:", "tel:")):
            continue
        clean_path = target.split("#")[0].split("?")[0]
        if not clean_path:
            continue
        resolved = (repo_root / clean_path).resolve()
        if not resolved.exists():
            broken.append(clean_path)
    return sorted(set(broken))


def audit_repo(repo_root):
    readme_path = find_readme(repo_root)
    checks = []
    actions = []
    score = 0

    def record(name, earned, possible, status, detail, fix=None, priority="P1"):
        nonlocal score
        score += earned
        checks.append({
            "check": name,
            "earned": earned,
            "possible": possible,
            "status": status,
            "detail": detail,
        })
        if fix:
            actions.append({"priority": priority, "check": name, "fix": fix})

    if not readme_path:
        record(
            "README Exists",
            0,
            20,
            "FAIL",
            "No README.md found at repository root.",
            "Create a README.md using the 7-block Conversion Architecture.",
            "P0",
        )
        return {"repo": str(repo_root), "score": 0, "checks": checks, "actions": actions}

    text = readme_path.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    top_35 = "\n".join(lines[:35])

    # 1. Above-the-fold clarity (15 pts)
    has_h1 = bool(re.search(r"^\s*(#\s+\S|<h1\b)", top_35, re.MULTILINE | re.IGNORECASE))
    prose_lines_top = []
    for l in lines[:25]:
        s = l.strip()
        if not s or s.startswith(("#", "![", "[![", "<img", "---", "|")):
            continue
        plain = re.sub(r"<[^>]+>", "", s).strip()
        if len(plain) >= 30:
            prose_lines_top.append(plain)
    if has_h1 and prose_lines_top:
        record("Above-the-Fold Clarity", 15, 15, "PASS", "Title and value proposition appear in top 25 lines.")
    elif has_h1:
        record(
            "Above-the-Fold Clarity",
            7,
            15,
            "WARN",
            "Title found, but no clear 1-2 sentence value proposition in top 25 lines.",
            "Add a sharp 1-sentence value prop (what it is + who it's for + what it replaces) right under the title.",
            "P0",
        )
    else:
        record(
            "Above-the-Fold Clarity",
            0,
            15,
            "FAIL",
            "Missing clear top-level heading and above-the-fold value proposition.",
            "Add an H1 title and 1-sentence value prop in the first 15 lines.",
            "P0",
        )

    # 2. Proof Visual (GIF / Screenshot / Video) (20 pts)
    all_media = IMG_MD_RE.findall(text) + IMG_HTML_RE.findall(text)
    non_badge_media = [m for m in all_media if not BADGE_HOST_RE.search(m)]
    top_media = [
        m for m in (IMG_MD_RE.findall(top_35) + IMG_HTML_RE.findall(top_35))
        if not BADGE_HOST_RE.search(m)
    ]
    if top_media:
        record("Proof Visual (Above the Fold)", 20, 20, "PASS", f"Found {len(non_badge_media)} non-badge visual(s), with media in top 35 lines.")
    elif non_badge_media:
        record(
            "Proof Visual (Above the Fold)",
            12,
            20,
            "WARN",
            f"Found {len(non_badge_media)} visual(s), but none appear in the top 35 lines.",
            "Move your best 15-30s demo GIF or annotated screenshot right under the hero.",
            "P0",
        )
    else:
        record(
            "Proof Visual (Above the Fold)",
            0,
            20,
            "FAIL",
            "No screenshots, GIFs, or demo videos detected in README.",
            "Record a crisp 15-30s demo GIF (using VHS/asciinema for CLIs or screen recording for UIs) and place it above the fold.",
            "P0",
        )

    # 3. 60-Second Quickstart & Code Examples (15 pts)
    has_quickstart_heading = bool(
        re.search(r"^#{1,3}\s+.*(quick\s*start|install|getting\s*started|usage|try\s*it)", text, re.MULTILINE | re.IGNORECASE)
    )
    code_blocks = re.findall(r"```", text)
    num_code_blocks = len(code_blocks) // 2
    if has_quickstart_heading and num_code_blocks >= 2:
        record("60-Second Quickstart", 15, 15, "PASS", f"Quickstart/install section present with {num_code_blocks} code blocks.")
    elif has_quickstart_heading or num_code_blocks >= 1:
        record(
            "60-Second Quickstart",
            8,
            15,
            "WARN",
            f"Partial quickstart (heading={has_quickstart_heading}, code_blocks={num_code_blocks}).",
            "Add a dedicated Quickstart section with <=3 copy-paste commands plus expected output.",
            "P0",
        )
    else:
        record(
            "60-Second Quickstart",
            0,
            15,
            "FAIL",
            "No Quickstart/Install section or code examples found.",
            "Add a copy-paste 60-second Quickstart with install command and working example.",
            "P0",
        )

    # 4. Differentiation / Comparison / Benchmarks (15 pts)
    has_comparison = bool(
        re.search(r"(^#{1,3}\s+.*(why|compar|alternativ|benchmark|vs\.?|tradeoff)|\bvs\.?\b)", text, re.MULTILINE | re.IGNORECASE)
    )
    has_table = bool(re.search(r"^\|.+\|\s*\n\|[\s:|-]+\|", text, re.MULTILINE))
    if has_comparison and has_table:
        record("Differentiation & Benchmarks", 15, 15, "PASS", "Includes comparison/benchmark section with structured table.")
    elif has_comparison:
        record(
            "Differentiation & Benchmarks",
            9,
            15,
            "WARN",
            "Mentions comparison/benchmarks, but lacks a scannable comparison table.",
            "Add an honest side-by-side comparison table against top 2 alternatives (including where alternatives win).",
            "P1",
        )
    else:
        record(
            "Differentiation & Benchmarks",
            0,
            15,
            "FAIL",
            "No 'Why this?' comparison, alternatives, or benchmarks section found.",
            "Add a 'Why <Name>?' section comparing against the status quo and top 2 alternatives.",
            "P1",
        )

    # 5. Anti-Slop Copy Quality (15 pts)
    slop = slop_check.analyze_text(text)
    if slop["critical_count"] == 0 and slop["score"] >= 85:
        record("Anti-Slop Copy Quality", 15, 15, "PASS", f"Cleanliness score {slop['score']}/100 ({slop['quantitative_proof_signals']} quantitative proof signals).")
    elif slop["score"] >= 65:
        record(
            "Anti-Slop Copy Quality",
            8,
            15,
            "WARN",
            f"Cleanliness score {slop['score']}/100 ({slop['critical_count']} critical, {slop['warning_count']} warnings).",
            "Run slop_check.py on README.md and replace flagged AI buzzwords with concrete facts.",
            "P1",
        )
    else:
        record(
            "Anti-Slop Copy Quality",
            0,
            15,
            "FAIL",
            f"Heavy marketing slop detected (score {slop['score']}/100, {slop['critical_count']} critical flags).",
            "Run slop_check.py on README.md and strip all generic hype verbs/adjectives.",
            "P0",
        )

    # 6. Trust, Community & Hygiene (10 pts)
    has_license = any((repo_root / n).exists() for n in ("LICENSE", "LICENSE.md", "LICENSE.txt", "COPYING"))
    has_contrib = any((repo_root / n).exists() for n in ("CONTRIBUTING.md", ".github/CONTRIBUTING.md"))
    has_issue_tpl = (repo_root / ".github" / "ISSUE_TEMPLATE").exists() or (repo_root / ".github" / "ISSUE_TEMPLATE.md").exists()
    has_ci = (repo_root / ".github" / "workflows").exists()
    trust_hits = sum([has_license, has_contrib, has_issue_tpl, has_ci])
    trust_pts = min(10, (4 if has_license else 0) + (2 if has_contrib else 0) + (2 if has_issue_tpl else 0) + (2 if has_ci else 0))
    missing_trust = []
    if not has_license:
        missing_trust.append("LICENSE")
    if not has_contrib:
        missing_trust.append("CONTRIBUTING.md")
    if not has_issue_tpl:
        missing_trust.append(".github/ISSUE_TEMPLATE")
    if not has_ci:
        missing_trust.append(".github/workflows")

    if trust_pts == 10:
        record("Trust & Community Files", 10, 10, "PASS", "LICENSE, CONTRIBUTING, Issue Templates, and CI workflows all present.")
    else:
        record(
            "Trust & Community Files",
            trust_pts,
            10,
            "WARN" if has_license else "FAIL",
            f"Present: {trust_hits}/4. Missing: {', '.join(missing_trust)}.",
            f"Add missing trust/contributor files: {', '.join(missing_trust)}.",
            "P0" if not has_license else "P2",
        )

    # 7. Link Integrity, Badge Hygiene & Package Metadata (10 pts)
    broken_links = check_broken_relative_links(repo_root, text)
    badges = [m for m in all_media if BADGE_HOST_RE.search(m)]
    pkg = inspect_package_metadata(repo_root)

    hygiene_pts = 10
    hygiene_notes = []
    if broken_links:
        hygiene_pts -= 5
        hygiene_notes.append(f"{len(broken_links)} broken local link(s): {', '.join(broken_links[:3])}")
        actions.append({
            "priority": "P0",
            "check": "Link Integrity",
            "fix": f"Fix broken relative paths in README.md: {', '.join(broken_links[:5])}",
        })
    if len(badges) > 7:
        hygiene_pts -= 2
        hygiene_notes.append(f"badge clutter ({len(badges)} badges; keep 3-5)")
        actions.append({
            "priority": "P2",
            "check": "Badge Hygiene",
            "fix": f"Trim README badges from {len(badges)} down to 3-5 high-signal badges.",
        })
    if pkg["manifest"] and not (pkg["has_description"] and pkg["has_keywords"]):
        hygiene_pts -= 3
        hygiene_notes.append(f"{pkg['manifest']} missing description or keywords")
        actions.append({
            "priority": "P1",
            "check": "Package Metadata",
            "fix": f"Populate description, keywords, and homepage in {pkg['manifest']} for registry SEO.",
        })

    hygiene_pts = max(0, hygiene_pts)
    record(
        "Links, Badges & Metadata",
        hygiene_pts,
        10,
        "PASS" if hygiene_pts == 10 else "WARN",
        "; ".join(hygiene_notes) if hygiene_notes else "Links valid, badge count clean, manifest metadata healthy.",
    )

    # Always remind about GitHub Web UI settings that local files cannot verify
    actions.append({
        "priority": "P1",
        "check": "GitHub Web UI Settings (Manual Check)",
        "fix": "Verify on GitHub.com: custom 1280x640 Social Preview image, <=120-char About description, 8-15 Topics, and Website URL.",
    })

    priority_order = {"P0": 0, "P1": 1, "P2": 2}
    actions.sort(key=lambda a: priority_order.get(a["priority"], 9))

    return {
        "repo": str(repo_root),
        "readme": str(readme_path.name),
        "score": score,
        "checks": checks,
        "slop_summary": {
            "score": slop["score"],
            "critical_count": slop["critical_count"],
            "warning_count": slop["warning_count"],
        },
        "actions": actions,
    }


def format_markdown(report):
    sc = report["score"]
    verdict = "LAUNCH READY" if sc >= 85 else ("NEEDS POLISH" if sc >= 70 else "FIX BEFORE LAUNCH")
    lines = [
        f"# Catflooded Repo Marketing Audit: `{Path(report['repo']).name}`",
        f"- **Marketing Readiness Score:** **{sc}/100** ({verdict})",
        "",
        "## Scorecard",
        "| Category | Score | Status | Details |",
        "| :--- | ---: | :--- | :--- |",
    ]
    for c in report["checks"]:
        lines.append(f"| {c['check']} | {c['earned']}/{c['possible']} | {c['status']} | {c['detail']} |")

    lines.extend(["", "## Prioritized Action Plan"])
    for a in report["actions"]:
        lines.append(f"- **[{a['priority']}] {a['check']}:** {a['fix']}")
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description="Audit a local GitHub repo for marketing readiness.")
    parser.add_argument("repo_path", nargs="?", default=".", help="Path to local repository root (default: .)")
    parser.add_argument("--json", action="store_true", dest="as_json", help="Output JSON.")
    args = parser.parse_args()

    repo_root = Path(args.repo_path).resolve()
    if not repo_root.is_dir():
        print(f"Error: directory not found: {repo_root}", file=sys.stderr)
        sys.exit(2)

    report = audit_repo(repo_root)
    if args.as_json:
        print(json.dumps(report, indent=2))
    else:
        print(format_markdown(report))


if __name__ == "__main__":
    main()
