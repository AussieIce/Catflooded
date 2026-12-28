# Launch Engine & Compounding Growth Loops

A single launch spike fades in 48 hours. Real growth combines a **sequenced launch** (to get initial signal and momentum) with **compounding loops** (so traffic and adoption keep growing while you build).

---

## 1. The 3-Phase Launch Sequence

### Phase 0: Pre-Launch (T-7 to T-1)
Goal: Validate positioning and eliminate conversion leaks *before* public traffic hits.
- [ ] **Ship the Proof Asset:** 15–30s crisp demo GIF/video + reproducible benchmark or before/after screenshot.
- [ ] **Fix the Conversion Surface:** Audit README (`scripts/audit_repo_marketing.py`) or landing page above-the-fold.
- [ ] **Create Custom Social Preview (OG Image):** 1280x640 (GitHub) / 1200x630 (Web) — verify unfurl on X, LinkedIn, Discord, Slack.
- [ ] **Private Stress Test (5–10 target users):** Ask them to install/try while you watch or read their feedback. Fix every point where they hesitate.
- [ ] **Prep Tracking:** Generate channel-specific UTM links (`scripts/utm_builder.py`) and verify analytics / GitHub traffic insights.
- [ ] **Warm Up:** Post 1–2 "building in public" problem/benchmark teasers (no hard pitch) to see which angle gets the most replies.

### Phase 1: Staggered Launch Week (Days 1–7)
Never fire every channel on the same hour. Stagger launches so **early feedback from Channel 1 improves your copy for Channel 2**.

| Day | Primary Action | Secondary Action |
| :--- | :--- | :--- |
| **Day 1 (Tue)** | **Show HN** (8:30 AM ET) OR **Primary Niche Community / Subreddit** | Reply to every single comment; log every objection into your FAQ/README |
| **Day 2 (Wed)** | **X / Twitter Launch Thread** (incorporating Day 1's sharpest hook) | Share in 2–3 relevant Discord/Slack `#showcase` channels |
| **Day 3 (Thu)** | **LinkedIn Narrative Post** + **Dev.to / Blog Deep Dive** | Pitch 5–10 curated newsletters (e.g., Console.dev, TLDR, niche Substacks) |
| **Day 4 (Fri)** | **Second-wave Subreddits** (tailored angle: benchmark or tutorial) | Submit to relevant **Awesome-lists** & directories |
| **Day 5–7** | **Ship v1.0.x Patch Release** fixing top launch-week user requests | Publish "What we learned / fixed from 1,000 visitors" follow-up post (often outperforms Day 1!) |

*(For SaaS / Consumer / Visual products, slot **Product Hunt** on Tue/Wed/Thu once your landing page and onboarding are battle-tested from smaller community launches.)*

### Phase 2: Days 8–90 Compounding Engine
Turn one-off launches into repeatable acquisition:
1. **The "Launch Again" Cadence:** Every major milestone (v1.1, new integration, benchmark breakthrough, 1k stars, major case study) earns a fresh mini-launch.
2. **Objection -> Content Pipeline:** Every recurring question in Issues, Discord, or sales calls becomes a short doc page, blog post, or 45s demo video.
3. **Weekly Funnel Review (15 mins):** Check top referrers, landing-to-activation rate, and drop-off point. Fix the *single biggest bottleneck* before chasing more traffic.

---

## 2. Five Compounding Growth Loops (Pick 1–2 That Fit Your Product)

| Loop Type | How It Works | Best For |
| :--- | :--- | :--- |
| **1. Artifact / Output Sharing Loop** | Users create something with your tool (a badge, report, chart, embed, config, generated image) that naturally carries a subtle `"Built with X"` link/credit | Dev tools, SaaS utilities, generators, analytics, design tools |
| **2. Template / Integration SEO Loop** | Publish high-intent `"How to use <YourTool> with <PopularFramework>"` or `"<Competitor> Alternative"` pages and starter templates | Open-source libraries, SaaS, APIs, plugins |
| **3. Free Micro-Tool / Lead Magnet Loop** | Ship a tiny free web calculator, grader, linter, or interactive playground that solves 1 urgent sub-problem and bridges naturally to the main product | SaaS, agencies, courses, B2B tools, dev tools |
| **4. Release & Contributor Loop** | Every release credits contributors, includes a shareable GIF, and tags ecosystem tools -> contributors & integrators amplify it | GitHub repos, open-source frameworks, plugins |
| **5. Referral / Invite Loop** | Give existing happy users a concrete reason to invite peers (shared workspaces, double-sided perks, exclusive templates, team features) | Consumer apps, newsletters, communities, collaborative SaaS |

---

## 3. Metrics That Matter (Avoid Vanity Traps)

Track **1 North Star Conversion Metric** + **3 Funnel Diagnostics**:

- **For GitHub Repos:**
  - *North Star:* Weekly active installs (`pip`/`npm`/`brew`/Docker pulls) or unique cloners — NOT just total stars.
  - *Diagnostics:* Unique visitors -> Star conversion rate (benchmark: 3–8% is solid, >10% is strong) | Quickstart completion / issue friction | Repeat release traffic.
- **For SaaS / Apps / Digital Products:**
  - *North Star:* Weekly Activated Users or Paid Conversions (Revenue).
  - *Diagnostics:* Landing -> Signup/Try rate | Signup -> "Aha" Activation rate | Day-7 / Day-30 Retention & Referral share.
- **For Content / Newsletters / Communities:**
  - *North Star:* Engaged subscribers / active weekly members.
  - *Diagnostics:* Visitor -> Subscribe rate | Open/reply rate | Forward/share rate.
