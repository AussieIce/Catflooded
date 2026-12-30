<div align="center">
  <br />
  <img src="https://raw.githubusercontent.com/AussieIce/Catflooded/main/assets/logo.png" width="128" height="128" alt="Catflooded 8-bit pixel-art cat logo" />
  <h1>Catflooded</h1>
  <p><strong>Zero-dependency growth operator &amp; MCP server — real GitHub/PyPI/social traction telemetry (<code>pulse</code>), active developer distribution radar (<code>distribute</code>), Built-with-Dogflooded flywheel, 100-point Repo Auditor, and Anti-Slop Copy Linter.</strong></p>
  <p>Works with Claude Code · Claude Desktop · Cursor · Windsurf · OpenAI Codex · Gemini CLI · Antigravity · VS Code Copilot · Cline · Roo Code · Zed · OpenCode (Grok / DeepSeek / Local)</p>
  <p>Built to make projects created with <a href="https://github.com/AussieIce/Dogflooded"><strong>Dogflooded</strong></a> get real developer traction — and drive organic discovery back to Dogflooded</p>
  <p>
    <a href="https://pypi.org/project/catflooded/"><img src="https://img.shields.io/badge/PyPI-v1.1.0-0a84ff?style=flat-square" alt="PyPI v1.1.0" /></a>
    <a href="https://github.com/AussieIce/Catflooded/actions/workflows/test.yml"><img src="https://img.shields.io/github/actions/workflow/status/AussieIce/Catflooded/test.yml?style=flat-square&label=tests" alt="Tests" /></a>
    <a href="https://github.com/AussieIce/Catflooded/blob/main/LICENSE"><img src="https://img.shields.io/badge/license-MIT-34c759?style=flat-square" alt="License: MIT" /></a>
    <a href="#requirements"><img src="https://img.shields.io/badge/python-3.8%2B%20stdlib%20only-1c1c1e?style=flat-square" alt="Python 3.8+ stdlib only" /></a>
    <a href="#quickstart"><img src="https://img.shields.io/badge/CLI%20%2B%20Skill-zero%20API%20keys-5e5ce6?style=flat-square" alt="CLI and AI Skill" /></a>
    <a href="https://github.com/AussieIce/Dogflooded"><img src="https://img.shields.io/badge/Companion-Dogflooded-ff9f0a?style=flat-square" alt="Companion: Dogflooded" /></a>
  </p>
  <p>
    <a href="#quickstart">Quickstart</a> &nbsp;·&nbsp;
    <a href="#benchmarks">Benchmarks</a> &nbsp;·&nbsp;
    <a href="#cli-toolkit">CLI Toolkit</a> &nbsp;·&nbsp;
    <a href="#comparison">Comparison</a> &nbsp;·&nbsp;
    <a href="#safety--limits">Safety &amp; Limits</a> &nbsp;·&nbsp;
    <a href="#tests">Tests</a> &nbsp;·&nbsp;
    <a href="#companion-project-dogflooded">Dogflooded</a>
  </p>
  <br />
  <img src="https://raw.githubusercontent.com/AussieIce/Catflooded/main/assets/demo.svg" width="800" alt="Catflooded v1.0.4 Terminal Demo" />
</div>

<br />

> [!IMPORTANT]
> **Free & Open Source — Permanently.** If AI helped build it, it stays free. Catflooded is and will always remain free and open source under the [MIT License](https://github.com/AussieIce/Catflooded/blob/main/LICENSE). It will never be put behind a paywall, requires no account or API key for core commands, and will never be locked behind a third-party platform.

---

## Why Catflooded

Most good GitHub repos, indie tools, and products stall at 12 stars or 0 clicks for three measurable reasons: **leaky conversion surfaces** (no visual proof or 60-second quickstart above the fold), **AI marketing slop** (generic buzzwords that get downvoted on HN and Reddit), and **blind launching** (posting once without checking live trends or tracking which channel converts).

- **Real Traction Telemetry (`catflooded pulse`)** — Pulls verifiable GitHub stars, 14-day unique visitors, external referrers, PyPI downloads (with explicit bot/mirror noise warnings), and social post cadence/engagement logs. Detects burst-post throttling (`<18h` apart), zero external referrers, and 100-view test-bucket stalls instead of handing out fake 90/100 grades.
- **Active Developer Distribution Radar (`catflooded distribute`)** — Scans GitHub for active `awesome-*` lists (with direct PR URLs + ready 1-line entries) and live Hacker News / Dev.to threads where developers are discussing your exact pain point, then generates zero-slop Show HN, Reddit, and value-first reply drafts. Pass `--dogflooded-flywheel` to attach a clean Built-with-Dogflooded attribution note.
- **Native Zero-Dependency MCP Server (`catflooded-mcp`)** — Exposes `cat_pulse`, `cat_distribute`, `cat_audit`, `cat_slop`, and `cat_reel` over stdio JSON-RPC 2.0 so Antigravity, Claude Code, Cursor, and Codex can run real growth checks automatically.
- **100-Point GitHub Repo Auditor (`catflooded audit`)** — Deterministic `<4 ms` inspection of any local repository's above-the-fold clarity, proof visuals, 60-second quickstart, comparison tables, broken relative links, badge hygiene, trust files (`LICENSE`, `CONTRIBUTING.md`, CI, issue templates), and package manifest metadata (`pyproject.toml`, `package.json`, `Cargo.toml`).
- **Live Trend Radar & Reality-Grounded Reel Grader (`catflooded trends` / `catflooded reel`)** — Pulls live HN/GitHub/Reddit/Dev.to trends, grades real post-publish Reel views/engagement (`--actual-views`), and enforces non-ad script hygiene + 1-Reel/day cadence rules.
- **CI-Ready Anti-Slop Copy Linter (`catflooded slop --strict`)** — Catches banned AI hype verbs, unbacked superlatives, cliché openers, emoji spam, wall-of-text paragraphs, and missing quantitative proof (**`100.0%` precision and `100.0%` recall** on the 20-sample labeled benchmark corpus).

---

## Quickstart

### Run with `uvx` (zero install, zero clone)

```bash
uvx catflooded audit .
```

### Install from PyPI with `pip`

```bash
pip install catflooded
catflooded --version
catflooded audit .
catflooded launch-kit . --url https://github.com/you/your-repo --campaign launch-v1
```

<details>
<summary><strong>Setup for all 12 AI Coding Agents (Claude Code, Cursor, Windsurf, Codex, Gemini CLI, Antigravity, VS Code Copilot, Cline, Roo Code, Zed, OpenCode)</strong></summary>

<br />

Catflooded ships with a progressive-disclosure [`SKILL.md`](https://github.com/AussieIce/Catflooded/blob/main/SKILL.md), [`plugin.json`](https://github.com/AussieIce/Catflooded/blob/main/plugin.json), [`rules/AGENTS.md`](https://github.com/AussieIce/Catflooded/blob/main/rules/AGENTS.md), and 6 channel playbooks in [`references/`](https://github.com/AussieIce/Catflooded/tree/main/references):

- **Antigravity / Gemini CLI:** Copy or clone this repo into `~/.gemini/config/skills/catflooded/` (or `.agents/skills/catflooded/` inside any workspace).
- **Claude Code / Cursor / Windsurf / Codex / Cline / Roo Code / Zed:** Point your agent's skill or rules loader at `SKILL.md` and `rules/AGENTS.md`.

**Direct CLI quick commands:**
```bash
catflooded audit /path/to/repo
catflooded trends --topic "ai agents" --sources hn,github,devto
catflooded deconstruct viral_post.txt
catflooded slop README.md --strict
catflooded utm --url https://github.com/AussieIce/Catflooded --campaign launch-v1
catflooded launch-kit . --url https://github.com/AussieIce/Catflooded --offline
```

</details>

---

## Benchmarks

All numbers below are produced directly by [`benchmarks/run_bench.py`](https://github.com/AussieIce/Catflooded/blob/main/benchmarks/run_bench.py) using Python standard library only (zero external dependencies, reproducible in `<1 second`):

### 1. Local Execution Latency (Mean per Run, `n = 20` Iterations)

| Command / Module | Mean Latency | Scope |
| :--- | ---: | :--- |
| `audit_repo (self)` | **3.91 ms** | Full 7-category 100-point repo & link audit |
| `slop_check (README.md)` | **1.85 ms** | Full Markdown strip + regex slop & proof scan |
| `viral_deconstruct` | **0.03 ms** | Hook classification + Instagram blueprint synthesis |
| `utm_builder (12 channels)` | **0.11 ms** | Query-preserving UTM encoding across 12 channels |
| `launch_kit (--offline)` | **3.84 ms** | Combined audit + 12-channel UTM Markdown brief |

### 2. Anti-Slop Classifier Accuracy (`n = 20` Labeled Hype vs. Grounded Snippets)

| Metric | Result | Counts |
| :--- | ---: | :--- |
| **Precision** | **100.0%** | `TP = 10`, `FP = 0` |
| **Recall** | **100.0%** | `TN = 10`, `FN = 0` |

### 3. 100-Point Repo Auditor Tier Discrimination

| Repo Archetype | Readiness Score | Verdict |
| :--- | ---: | :--- |
| Bare Repo (no `README.md`) | **0 / 100** | `FIX BEFORE LAUNCH` |
| Slop README (hype copy, no proof/quickstart/license) | **25 / 100** | `FIX BEFORE LAUNCH` |
| Mid Repo (clean copy + quickstart + license, no visual/vs) | **59 / 100** | `FIX BEFORE LAUNCH` |
| **Catflooded (Launch-Ready Self-Audit)** | **100 / 100** | **`LAUNCH READY`** |

**Reproduce all benchmarks in one command:**

```bash
python benchmarks/run_bench.py
```

---

## CLI Toolkit

| Command | What It Does | Example |
| :--- | :--- | :--- |
| `audit` | 100-point repo conversion & hygiene audit (`--json` supported) | `catflooded audit /path/to/repo` |
| `trends` | Live trend & viral hook scanner across HN, GitHub, Reddit, Dev.to | `catflooded trends --topic "python" --sources hn,github,devto` |
| `deconstruct` | Reverse-engineer why a post went viral + Instagram Reel/Carousel cues | `catflooded deconstruct viral_post.txt` |
| `reel` | 100-point Reel virality & anti-ad-fatigue scorer + live trend ideator | `catflooded reel spec.json --strict` / `catflooded reel --ideate MyRepo` |
| `slop` | Lint README, landing page, or social draft for AI cliches (`--strict` for CI) | `catflooded slop README.md --strict` |
| `utm` | Build consistent UTM-tagged launch URLs (Markdown, CSV, JSON) | `catflooded utm --url https://github.com/AussieIce/Catflooded --campaign launch-v1` |
| `launch-kit` | 1-command combined repo audit + live trend radar + UTM launch brief | `catflooded launch-kit . --url https://github.com/AussieIce/Catflooded` |

---

## Comparison

Honest tradeoffs against common alternatives:

| Approach | Zero Dependencies | Live Trend Radar | Viral Post Deconstruction | Repo Conversion Audit & Anti-Slop CI | Where Alternatives Win |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Catflooded (MIT)** | Yes (stdlib) | Yes (HN, GitHub, Reddit, Dev.to) | Yes (CLI + Instagram/Social playbooks) | Yes (100-pt rubric + `--strict` CI) | Best for solo devs, open-source maintainers, and AI-agent-driven launches |
| **Generic LLM Prompts** | N/A | No live API pull | Ad-hoc, inconsistent | No deterministic scoring or CI gate | Faster for quick 1-off brainstorming without installing a CLI |
| **Paid Growth SaaS (SparkToro, Buffer, Hootsuite)** | No ($$$/mo) | Paid audience panels | Manual or paid add-ons | No GitHub README / repo audit | Better for enterprise multi-seat scheduling, paid ad attribution, and team approvals |
| **Dogflooded (Sibling Repo)** | Yes (stdlib) | N/A (code intelligence) | N/A | N/A | Use [Dogflooded](https://github.com/AussieIce/Dogflooded) to **build & ship code** with -75% to -98% fewer tokens; use **Catflooded** to **audit & launch** what you built |

---

## Safety & Limits

- **Zero outbound calls except `trends` / online `launch-kit`:** `audit`, `slop`, `deconstruct`, `utm`, and `launch-kit --offline` run 100% locally with zero network requests.
- **Deterministic heuristics, not an LLM:** `slop` and `deconstruct` catch predictable hype patterns, structural gaps, and pacing issues reproducibly in milliseconds, but they do not replace human judgment on domain accuracy.
- **Public API rate limits:** `trends` uses unauthenticated public endpoints (HN Algolia, GitHub Search, Dev.to, Reddit JSON). Reddit may rate-limit datacenter IPs, so HN, GitHub, and Dev.to are enabled by default.
- **GitHub Web UI checks:** `audit` inspects local files; GitHub Web UI metadata (Topics and custom 1280×640 Social Preview upload) must still be verified on github.com.

---

## Requirements

- **Python 3.8+** — Standard library only, zero `pip` dependencies (CI-tested on Python 3.10 & 3.12 across Ubuntu and Windows).

## Tests

30 automated unit, benchmark & CLI integration tests on Ubuntu and Windows CI (`0` failures, `0` skips):

```bash
python -m unittest discover -s tests -v
```

CI runs the full test matrix (Python 3.10 & 3.12 on Ubuntu & Windows), `slop --strict` against `README.md`, `SKILL.md`, and `marketing/`, `audit .`, plus `python -m build` and `twine check` on every push.

---

## Companion Project: Dogflooded

Still building your codebase before launch? Pair **Catflooded** with **[Dogflooded](https://github.com/AussieIce/Dogflooded)** — our zero-dependency local MCP server for AI coding agents.

| Stage | Tool | What It Handles |
| :--- | :--- | :--- |
| **Build & Ship** | **[Dogflooded](https://github.com/AussieIce/Dogflooded)** | Cut AI coding tokens up to 99%, AST slicing, zero-echo edits, 18 connected-app log filters |
| **Audit & Launch** | **[Catflooded](https://github.com/AussieIce/Catflooded)** | 100-point GitHub Repo Auditor, Live Trend Radar (HN, GitHub, Reddit, Dev.to), Viral Post Deconstructor & Anti-Slop Copy Linter |

```bash
# Try Dogflooded in one command (MIT · Python 3.10+ stdlib only · zero config)
uvx dogflooded
# or
pip install dogflooded
```

---

## Contributing & License

- **License:** [MIT](https://github.com/AussieIce/Catflooded/blob/main/LICENSE)
- **Contributing:** See [CONTRIBUTING.md](https://github.com/AussieIce/Catflooded/blob/main/CONTRIBUTING.md)
- If Catflooded helps your launch get real traction, star the repo or open an issue sharing what worked.
