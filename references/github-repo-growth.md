# GitHub Repository Growth Playbook

A GitHub repository is a landing page, a technical product, and a community funnel all at once. Most good repos stall at <100 stars because visitors cannot tell what the repo does, see it work, or run it within 60 seconds.

---

## 1. The 7-Block High-Converting README Architecture

Structure `README.md` top-to-bottom in this exact order:

### Block 1: Above-the-Fold Hero (First 15 Lines)
- **Clean title + optional crisp logo** (no oversized 600px banner pushing value off-screen).
- **1-sentence value proposition** stating *what it is*, *who it's for*, and *what it replaces*.
- **3–5 signal badges max** (Build/CI status, Latest Release/PyPI/npm version, License, Downloads/Stars). Never spam 15 badges.
- **Quick-jump links:** `Demo` · `Quickstart` · `Benchmarks` · `Docs` · `Discord/Discussions`.

### Block 2: The Proof Visual (Mandatory)
- **A 10–30 second GIF, WebM/MP4, or crisp annotated screenshot** right below the hero.
- For CLIs: use `vhs` (Charmbracelet) or `asciinema` converted to GIF/SVG so text is razor-sharp, dark-mode friendly, and under 5 MB.
- For UIs/Web Apps: show the **outcome** first, not the login screen.
- For Libraries/SDKs: show a **5–10 line "before vs. after" code block** that makes the ergonomics obvious at a glance.

### Block 3: The 60-Second Quickstart
- Copy-pasteable install + first working output in **<= 3 commands**.
- Show the **exact expected output** so the reader knows what success looks like.
- If setup requires API keys or heavy config, offer a `--demo` / mock mode or 1-click Codespace/StackBlitz/Docker command.

### Block 4: Why This? (Comparison & Differentiation)
- A concise **comparison table** against the 2–3 real alternatives (including "rolling your own").
- **Be ruthlessly fair.** Admit where alternatives win ("Use X if you need distributed clustering; use this if you want a single binary with zero ops"). Developers instantly trust honest tradeoffs and instantly bounce from rigged checkmark matrices.

### Block 5: Key Capabilities (3–5 Concrete Bullets)
- Group by *user outcome*, not internal architecture jargon.
- Pair each capability with a concrete number, constraint, or micro-example.

### Block 6: Benchmarks / Architecture / Deep Dive
- Link to reproducible benchmark scripts (`/benchmarks`) rather than unverified claims.
- Include a clean Mermaid diagram if the architecture is a selling point.

### Block 7: Trust, Contributing & Call to Action
- **Clear License** (MIT / Apache-2.0 for adoption; explain clearly if AGPL/BSL/source-available).
- **Roadmap / Good First Issues** link for contributors.
- **Low-friction CTA:** "If this saves you time, star the repo or open an issue with your use case."

---

## 2. GitHub Metadata & Discovery Optimization (Free Traffic)

Most maintainers neglect the 4 metadata surfaces GitHub's search, Explore, and social unfurls rely on:

1. **About Description (<=120 chars):** Mirror your sharp 1-liner. Include the primary search keyword naturally.
2. **Website URL:** Point to live demo, interactive playground, or clean docs site — not back to the repo itself.
3. **Topics (8–15 tags):** Combine broad high-volume tags (`python`, `cli`, `developer-tools`) + specific problem tags (`ast`, `benchmark`, `postgres-migrations`) + ecosystem tags (`mcp`, `nextjs`, `rust`).
4. **Custom Social Preview Image (1280x640px):**
   - Set in `Settings -> General -> Social preview`.
   - Without this, every link shared on X, LinkedIn, Slack, Discord, and Reddit shows a generic GitHub avatar card — cutting CTR by 40–70%.
   - Design rule: Dark high-contrast background, bold 4–6 word headline, 1 crisp product/terminal visual, repo name + logo in corner. Readable at thumbnail size.

---

## 3. Distribution Channels Specific to Open Source

### A. Awesome-Lists & Curated Directories
- Search GitHub for `awesome-<your-domain>` repos with recent commits.
- Follow each repo's `CONTRIBUTING.md` strictly; write a neutral 1-sentence description (no hype words).
- Submit to relevant directories (e.g., `lib.rs`, `pypi`, `npm`, `mcp.so`, `alternativeto.net`, `console.dev`, `selfh.st`, `terminaltrove.com`).

### B. Release-Driven Marketing (Turn Every Release Into a Mini-Launch)
- Never publish empty release notes like "bug fixes and improvements."
- Structure every GitHub Release with:
  1. **Headline feature + GIF/screenshot**
  2. **Before/After or Benchmark delta**
  3. **Upgrade command**
  4. **Contributor shoutouts** (tag handles — contributors often share releases they're credited in)
- Repurpose every minor/major release into a short X post, Discord/Discussions update, and newsletter blurb.

### C. Ecosystem Piggybacking & Integration PRs
- Build 1–2 small, genuinely useful integrations or example templates for high-traffic adjacent frameworks (e.g., "Using X with Next.js / FastAPI / LangChain / Docker").
- Add your repo to official "Community Integrations" or "Ecosystem" docs of upstream tools where appropriate.

### D. Star-to-User-to-Contributor Funnel
- Stars are a vanity metric unless they convert to **installs/usage** and **word-of-mouth**.
- Add a lightweight `CONTRIBUTING.md`, issue templates (`bug`, `feature`), and 3–5 genuinely scoped `good first issue` tickets before launch day.
- Respond to the first 50 issues/PRs within 24 hours — early responsiveness is the #1 driver of organic GitHub word-of-mouth.

---

## 4. Repo Marketing Audit Checklist (Quick Reference)

Run `scripts/audit_repo_marketing.py` to score automatically, then verify manually:
- [ ] Visitor understands what it does in **<5 seconds**
- [ ] Proof visual (GIF/screenshot/before-after code) is **above the fold**
- [ ] Quickstart works in **<=3 copy-paste commands**
- [ ] Honest comparison vs. top 2 alternatives exists
- [ ] Custom **1280x640 social preview image** is uploaded
- [ ] **8–15 relevant GitHub Topics** and a crisp About description are set
- [ ] License, Releases, and Issue Templates are present
- [ ] Zero AI-slop buzzwords in README (`scripts/slop_check.py` clean)
