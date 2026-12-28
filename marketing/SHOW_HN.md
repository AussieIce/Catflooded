# Show HN Launch Copy

## Title (<=75 chars, zero hype adjectives)
```text
Show HN: Catflooded – Zero-dep CLI to audit repo marketing and scan live trends
```

## Author First Comment (Post Immediately After Submitting)
```text
Hi HN — I built Catflooded after noticing that a lot of solid open-source tools stall at ~15 stars because their README buries the quickstart, omits a visual demo, or sounds like generic AI marketing copy.

Catflooded is a zero-dependency Python 3.8+ CLI (and drop-in agent skill) that pairs with my earlier code-intelligence repo, Dogflooded. It has six subcommands:

- `catflooded audit .` — scores a local repo out of 100 across above-the-fold clarity, proof visuals, quickstart friction, comparison tables, broken relative links, badge clutter, trust files, and package metadata.
- `catflooded trends --topic "ai"` — queries public, zero-auth APIs (HN Algolia, 14-day GitHub breakouts, Reddit JSON, Dev.to) to show what is surging today and classifies the dominant title/hook patterns.
- `catflooded deconstruct post.txt` — scores a post's structural hooks (pattern interrupt, proof density, curiosity gap, save utility, sentence pacing) and outputs a reusable template + Instagram adaptation.
- `catflooded slop README.md --strict` — CI linter that fails builds if banned AI hype words or cliché openers slip into docs or launch posts.
- `catflooded utm` / `catflooded launch-kit` — generates consistent UTM links and a combined Markdown launch brief in 1 command.

Honest limits:
- `slop` and `deconstruct` are deterministic regex/structural heuristics, not an LLM — they catch obvious fluff fast and reproducibly, but they won't judge domain nuance.
- `audit` inspects local files; GitHub Web UI settings (Topics, Social Preview image) still have to be checked on github.com.
- Reddit's public JSON endpoint can rate-limit from datacenter IPs (HN, GitHub, and Dev.to are enabled by default).

Repo (MIT): https://github.com/AussieIce/Catflooded?utm_source=hackernews&utm_medium=social&utm_campaign=launch-v1&utm_content=show-hn
PyPI: `pip install catflooded`

Would love blunt feedback on what else makes you immediately close (or star) a GitHub repo.
```
