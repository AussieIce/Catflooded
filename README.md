<div align="center">
  <br />
  <img src="assets/logo.png" width="128" height="128" alt="Catflooded 8-bit pixel-art cat mascot" />
  <h1>Catflooded</h1>
  <p><strong>Zero-dependency growth marketing engine, live Trend Radar, Viral Post Deconstructor, 100-point GitHub Repo Auditor, and Anti-Slop Copy Linter — built as both a standalone Python CLI and a drop-in AI agent skill.</strong></p>
  <p>Sibling project to <a href="https://github.com/AussieIce/Dogflooded"><strong>Dogflooded</strong></a> · Works with Claude Code · Cursor · Windsurf · Codex · Gemini CLI · Antigravity · VS Code Copilot · Cline · Roo Code · Zed</p>
  <p>
    <a href="https://pypi.org/project/catflooded/"><img src="https://img.shields.io/badge/PyPI-v1.0.1-0a84ff?style=flat-square" alt="PyPI v1.0.1" /></a>
    <a href="https://github.com/AussieIce/Catflooded/actions/workflows/test.yml"><img src="https://img.shields.io/github/actions/workflow/status/AussieIce/Catflooded/test.yml?style=flat-square&label=tests" alt="Tests" /></a>
    <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-34c759?style=flat-square" alt="License: MIT" /></a>
    <a href="#quickstart"><img src="https://img.shields.io/badge/python-3.8%2B%20stdlib%20only-1c1c1e?style=flat-square" alt="Python 3.8+ stdlib only" /></a>
  </p>
  <p>
    <a href="#quickstart">Quickstart</a> &nbsp;·&nbsp;
    <a href="#why-catflooded">Why Catflooded</a> &nbsp;·&nbsp;
    <a href="#cli-toolkit">CLI Toolkit</a> &nbsp;·&nbsp;
    <a href="#comparison">Comparison</a> &nbsp;·&nbsp;
    <a href="#agent-skill-install">Agent Skill</a>
  </p>
  <br />
  <img src="assets/demo.svg" width="800" alt="Catflooded terminal demo showing repo audit, live trend radar, and viral post deconstruction" />
</div>

<br />

> [!IMPORTANT]
> **Free & Open Source — Permanently.** Catflooded is MIT-licensed with zero external Python dependencies, zero API keys required for core commands, and no account or subscription wall.

---

## Why Catflooded

Most good GitHub repos, indie apps, and products die at 12 stars or 0 clicks for three predictable reasons:

1. **Leaky conversion surfaces** — visitors cannot tell what the project does, see proof, or run it in under 60 seconds.
2. **AI marketing slop** — generic buzzwords get downvoted on Hacker News, ignored on X, flagged on Reddit, and scrolled past on Instagram.
3. **Blind launching** — posting once without checking live trends, studying what hooks are actually traveling today, or tracking which channel converts.

Catflooded replaces guesswork with **5 deterministic Python tools + 6 channel-native playbooks**:

- **Live Trend Radar (`trends`)** — pulls real-time surging discussions and breakout repos across **Hacker News, GitHub (14-day breakouts), Reddit, and Dev.to** with zero API keys, and classifies which hook patterns are winning right now.
- **Viral Post Deconstructor (`deconstruct`)** — reverse-engineers any high-performing post or caption into its exact psychological triggers (pattern interrupt, proof shock, curiosity gap, save utility, pacing) and outputs a fill-in-the-blank blueprint + **Instagram Reel/Carousel adaptation**.
- **100-Point GitHub Repo Auditor (`audit`)** — inspects any local repository's README, above-the-fold proof visuals, 60-second quickstart, comparison tables, broken relative links, trust files (`LICENSE`, `CONTRIBUTING.md`, CI, issue templates), badge hygiene, and package metadata.
- **Anti-Slop Copy Linter (`slop`)** — flags banned AI hype verbs/adjectives, cliché openers, emoji spam, wall-of-text paragraphs, and missing quantitative proof with `--strict` CI exit codes.
- **Consistent UTM Campaign Builder (`utm`)** — generates clean tracking URLs across **Show HN, Reddit, X, LinkedIn, Product Hunt, Dev.to, Discord, Newsletter, YouTube, Instagram Bio/Story, and GitHub README**.

---

## Quickstart

Zero dependencies — install from PyPI or run directly with Python 3.8+ standard library:

```bash
pip install catflooded
catflooded audit .
catflooded launch-kit . --url https://github.com/you/your-repo --campaign launch-v1
```

Or run without installing:

```bash
git clone https://github.com/AussieIce/Catflooded.git
cd Catflooded
python scripts/catflooded_cli.py audit .
```

Expected output (in <1 second):

```text
# Catflooded Repo Marketing Audit: `Catflooded`
- Marketing Readiness Score: 100/100 (LAUNCH READY)

| Category                      | Score | Status |
| Above-the-Fold Clarity        | 15/15 | PASS   |
| Proof Visual (Above the Fold) | 20/20 | PASS   |
| 60-Second Quickstart          | 15/15 | PASS   |
| Differentiation & Benchmarks  | 15/15 | PASS   |
| Anti-Slop Copy Quality        | 15/15 | PASS   |
| Trust & Community Files       | 10/10 | PASS   |
| Links, Badges & Metadata      | 10/10 | PASS   |
```

Or install as a local CLI command (`catflooded`):

```bash
pip install -e .
catflooded trends --topic "ai agents" --sources hn,github,devto
```

---

## CLI Toolkit

| Command | What It Does | Example |
| :--- | :--- | :--- |
| `audit` | 100-point repo conversion & hygiene audit (`--json` supported) | `catflooded audit /path/to/repo` |
| `trends` | Live trend & viral hook scanner across HN, GitHub, Reddit, Dev.to | `catflooded trends --topic "python" --sources hn,github,devto` |
| `deconstruct` | Reverse-engineer why a post went viral + Instagram Reel/Carousel cues | `catflooded deconstruct viral_post.txt` |
| `slop` | Lint README, landing page, or social draft for AI cliches (`--strict` for CI) | `catflooded slop README.md --strict` |
| `utm` | Build consistent UTM-tagged launch URLs (Markdown, CSV, JSON) | `catflooded utm --url https://github.com/AussieIce/Catflooded --campaign launch-v1` |
| `launch-kit` | 1-command combined repo audit + live trend radar + UTM launch brief | `catflooded launch-kit . --url https://github.com/AussieIce/Catflooded` |

---

## Comparison

Honest tradeoffs against common alternatives:

| Approach | Zero Dependencies | Live Trend Radar | Viral Post Deconstruction | Repo Conversion Audit & Anti-Slop CI | Where Alternatives Win |
| :--- | :---: | :---: | :---: | :---: | :--- |
| **Catflooded (MIT)** | Yes (stdlib) | Yes (HN, GitHub, Reddit, Dev.to) | Yes (CLI + Instagram/Social playbooks) | Yes (100-pt rubric + `--strict` CI) | Best for solo devs, open-source maintainers, and AI-agent-driven launches |
| **Generic ChatGPT / LLM Prompts** | N/A | No live API pull | Ad-hoc, inconsistent | No deterministic scoring or CI gate | Faster for quick 1-off brainstorming without cloning a repo |
| **Paid Growth SaaS (SparkToro, Buffer, Hootsuite)** | No ($$$/mo) | Paid audience panels | Manual or paid add-ons | No GitHub README / repo audit | Better if you need enterprise multi-seat scheduling, paid ad attribution, and team approvals |
| **Dogflooded (Sibling Repo)** | Yes (stdlib) | N/A (code intelligence) | N/A | N/A | Use [Dogflooded](https://github.com/AussieIce/Dogflooded) to **build & ship code** with -75% to -98% fewer tokens; use **Catflooded** to **market & launch** what you built |

---

## Agent Skill Install

Catflooded ships with a progressive-disclosure [SKILL.md](SKILL.md) and 6 reference playbooks in [references/](references/) so your AI coding agent can audit repos, spot trends, decode viral posts, and draft channel-native launch kits automatically:

- **Antigravity / Gemini CLI:** Copy this repo into `~/.gemini/config/skills/catflooded/` (or `.agents/skills/catflooded/` inside any workspace).
- **Claude Code / Cursor / Windsurf:** Point your workspace rules or skills loader at [SKILL.md](SKILL.md).

### Included Playbooks

- [references/positioning-and-proof.md](references/positioning-and-proof.md) — 1-page Positioning Canvas, Proof Hierarchy, and headline formulas
- [references/github-repo-growth.md](references/github-repo-growth.md) — 7-block README conversion architecture, Topics, Social Preview, Releases
- [references/viral-engineering-and-instagram.md](references/viral-engineering-and-instagram.md) — Viral mechanics, live trend-jacking, Instagram Reels & 4:5 Carousels
- [references/channel-playbooks.md](references/channel-playbooks.md) — Show HN, Reddit, X/Twitter, LinkedIn, Product Hunt, Dev.to, Cold Outreach, Discord
- [references/launch-and-compounding.md](references/launch-and-compounding.md) — 3-phase launch calendar & 5 compounding growth loops
- [references/anti-slop-and-qa.md](references/anti-slop-and-qa.md) — Banned buzzword list, 100-point rubric, Skeptic's Audit

---

## Tests

22 automated unit & CLI integration tests on Ubuntu and Windows CI (`0` failures, `0` skips):

```bash
python -m unittest discover -s tests -v
```

CI runs the full test matrix (Python 3.8, 3.10, 3.12 on Ubuntu & Windows), `slop_check --strict` against `README.md`, `SKILL.md`, and `marketing/`, plus wheel/sdist build verification on every push.

---

## Contributing & License

- **License:** [MIT](LICENSE)
- **Contributing:** See [CONTRIBUTING.md](CONTRIBUTING.md) — PRs for new trend sources, channel playbooks, and viral hook detectors are welcome.
- If Catflooded helps your launch get real traction, star the repo or open an issue sharing what worked.
