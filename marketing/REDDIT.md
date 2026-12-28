# Reddit Launch Post (r/SideProject, r/opensource, r/Python)

> **Pre-flight:** Check subreddit self-promo/Showoff rules before posting. Lead with utility and honest tradeoffs.

## Title
```text
I built a 0-dependency Python CLI that audits GitHub repo marketing (100-pt rubric), scans live trends, and lints out AI slop
```

## Body
```text
I kept seeing solid open-source projects stall at 10-20 stars even when the code was great — usually because the README had no visual proof above the fold, broken relative links, or generic AI buzzwords.

So I built **Catflooded** (MIT, Python 3.8+ stdlib only, zero external dependencies).

What it does in <1 second:
- `catflooded audit .` — scores any local repo out of 100 across hero clarity, proof visuals, quickstart friction, comparison tables, broken links, badge clutter, and trust files (`LICENSE`, CI, issue templates).
- `catflooded trends --topic "python"` — pulls live trending posts from HN, 14-day GitHub breakouts, Reddit, and Dev.to with zero API keys and shows which title/hook patterns are winning.
- `catflooded deconstruct post.txt` — breaks down why a post travels (proof density, pattern interrupt, save utility, sentence pacing) and outputs a reusable blueprint.
- `catflooded slop README.md --strict` — CI linter that flags AI hype verbs/adjectives and cliché openers.
- `catflooded launch-kit . --url <url>` — combines audit + live trends + UTM tracking links into one Markdown brief.

It also ships with a `SKILL.md` and 6 channel playbooks if you use AI coding agents (Claude Code, Cursor, Antigravity, Codex, etc.).

GitHub (MIT): https://github.com/AussieIce/Catflooded?utm_source=reddit&utm_medium=social&utm_campaign=launch-v1&utm_content=launch-post
PyPI: `pip install catflooded`

Happy to run `catflooded audit` on anyone's repo in the comments if you want a quick scorecard.
```
