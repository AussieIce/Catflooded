# Channel-Native Playbooks (Templates, Rules & Anti-Patterns)

Never blast identical copy across channels. Every platform has its own immune system. Match the native culture or get ignored/banned.

---

## 1. Hacker News (`Show HN`)

**Physics:** Brutally skeptical, allergic to marketing adjectives, rewards engineering depth, honest tradeoffs, fast demos, and live author engagement.

- **Title format:** `Show HN: <Name> – <plain, factual 6–10 word description>`
  - *Good:* `Show HN: Sqlite-vec – single-file vector search extension in C`
  - *Bad:* `Show HN: Revolutionize your AI search with our blazing-fast next-gen vector DB!`
- **First comment (post immediately after submitting):**
  1. Why you built it (the exact personal/production frustration, 2–3 sentences).
  2. How it works under the hood (interesting technical decisions, constraints, architecture).
  3. Honest limitations & what you'd love feedback on (2–3 bullets).
  4. Link to live demo / reproducible benchmark.
- **Timing:** Tue–Thu, 8:00–10:30 AM US Eastern. Clear your calendar for 4 hours to reply thoughtfully to every technical question.
- **Anti-patterns:** Asking for upvotes (triggers vote-ring penalty), defensive replies to criticism, landing page requiring login before showing anything, buzzword titles.

---

## 2. Reddit (Subreddit-Native)

**Physics:** Moderators and users aggressively punish self-promotion. You win by framing the post as a **useful artifact, benchmark, story, or open-source share** — never an ad.

- **Pre-flight:** Read the target subreddit's rules (e.g., "Showoff Saturday" only, self-promo ratio, flair requirements).
- **High-performing angles:**
  1. **The "I built X to solve Y" Builder Post:** Lead with the problem, show a GIF/screenshot right in the post, explain what you learned, put the GitHub/product link cleanly at the bottom.
  2. **The Benchmark / Teardown Post:** Share genuine data ("I benchmarked 5 local RAG setups on 10k docs — here are the numbers"), mention your tool as one entry with full disclosure.
  3. **The Free Resource / Checklist Post:** Give 90% of the value in the post body so readers don't even *have* to click to benefit.
- **Anti-patterns:** Clickbait titles, posting the same link to 12 subreddits in 10 minutes (looks like spam), dropping a link with zero body text.

---

## 3. X / Twitter (Launch Thread & Build-in-Public)

**Physics:** The algorithm rewards **bookmarks, replies, and media dwell time**, and suppresses external links in the root tweet.

- **Post 1 (The Hook + Visual — NO external link in tweet 1):**
  - Line 1: Bold, concrete result or relatable pain (<=140 chars).
  - Line 2–3: What you built + 1 hard proof metric.
  - Attach: 15–30s native video/GIF (autoplay grabs scroll) or crisp before/after image.
- **Post 2 (The Link + 60s Quickstart):** Drop the GitHub/product URL + 1-line install/try command.
- **Posts 3–5 (Mechanism & Proof):** Show 3 distinct "aha" features or benchmark charts (1 visual per tweet where possible).
- **Post 6 (Honest Tradeoffs + CTA):** Who it's for, what's next, ask a specific question to trigger replies ("What's the most annoying part of [workflow] for you?").
- **Anti-patterns:** Putting the link in Tweet 1, "1/15 🧵👇" bloated threads with fluff, generic AI emoji bullet lists (`🚀✨💡🔥`).

---

## 4. LinkedIn (Founder / Operator Narrative)

**Physics:** Rewards personal stakes, clear business/engineering lessons, readable short lines, and native visuals/carousels.

- **Structure:**
  1. **Lines 1–2 (Above the "See more" fold):** Concrete counter-intuitive lesson, failure, or measurable outcome.
  2. **Context (3–4 short paragraphs):** What broke, what you tried, the insight that unlocked the result.
  3. **The Artifact:** Introduce the repo/product naturally as the solution you built/open-sourced.
  4. **Visual:** Single crisp diagram, benchmark chart, or 4–6 slide PDF carousel.
  5. **Link placement:** Put the link cleanly in the post (or first comment if testing reach) with a clear reason to click.
- **Anti-patterns:** Fake hustle broetry ("I fired my best engineer and learned this about B2B SaaS..."), wall-of-text paragraphs, corporate press-release tone.

---

## 5. Product Hunt

**Physics:** 24-hour sprint (starts 12:01 AM PT). Driven by **first 4 hours of velocity**, crisp visuals, and comment depth.

- **Tagline (<=60 chars):** Ultra-clear outcome, no jargon.
- **Gallery (4–5 images + 60s demo video):**
  - Slide 1: Hero value prop + clean UI shot
  - Slide 2: Before vs. After
  - Slide 3–4: Top 2 differentiating features with zoomed callouts
  - Slide 5: Pricing / Open-source / Social proof
- **Maker's First Comment:** Warm, human origin story + who it's built for + special PH offer (or open-source mission) + ask for blunt feedback.
- **Anti-patterns:** Launching without pre-warming your existing users/waitlist/network, buying fake upvotes (gets filtered/penalized), vague tagline.

---

## 6. Technical Blogs (Dev.to, Hashnode, Substack, Personal Blog)

**Physics:** Long-tail SEO + syndication + authority building.

- **Best formats:**
  1. **"How we built X" Architecture Deep Dive** (attracts senior engineers and HN/Lobste.rs links).
  2. **"X vs. Y vs. Z: Real Benchmarks"** (captures high-intent searchers comparing solutions).
  3. **Step-by-step Tutorial Solving a Specific Pain** (where your tool/repo is the cleanest way to do step 3).
- **Rule:** Set `canonical_url` to your own domain when cross-posting to Dev.to/Hashnode/Medium so you keep SEO equity.

---

## 7. Short-Form Video (YouTube Shorts, Reels, TikTok) & 90s Demos

**Physics:** First **2 seconds** decide 80% of retention. Visual motion + immediate payoff beats introductions.

- **Script skeleton (30–60s):**
  - **0–3s (Visual Hook):** Show the *end result* or painful broken state immediately ("Watch this cut a 45-second build down to 2 seconds"). Never start with "Hey guys, welcome back..."
  - **3–15s (The Problem):** Show the ugly old way on screen.
  - **15–45s (The Demo):** Live screen recording with tight zooms (no tiny 10px font) + fast cuts removing dead air.
  - **45–60s (Proof + CTA):** Show the final metric/result + simple CTA ("Repo link in bio / pinned comment").

---

## 8. Cold Outreach & Newsletter / Creator Pitching

**Physics:** Busy people delete anything that smells like a mail-merge template. Win with **brevity (<90 words), relevance, and zero-friction value**.

- **3-Touch Sequence (for B2B, partnerships, sponsors, or developer newsletters like TLDR / Console.dev / Bytes):**
  - **Touch 1 (Value + Proof, <=85 words):**
    - Subject: Plain, lowercase, specific (`quick question about [their workflow/newsletter]`, `open-source [category] tool — [metric]`).
    - Line 1: Specific observation proving you actually know their work.
    - Line 2: 1-sentence what it is + hardest proof metric.
    - Line 3: Low-friction ask ("Worth a 2-minute look? [link]" — not "Can we hop on a 30-min discovery call?").
  - **Touch 2 (Day 4 — New Proof):** Reply in the same thread with 1 new data point, demo GIF, or relevant user quote (<=50 words).
  - **Touch 3 (Day 9 — Graceful Close):** Short, zero-pressure close leaving the door open.

---

## 9. Discord, Slack & Niche Communities

**Physics:** Earned trust only. Dropping a link on day 1 gets you muted.

- **Playbook:**
  1. Answer 3–5 questions genuinely in the community first.
  2. Share only in designated `#showcase` / `#projects` / `#self-promo` channels, OR when directly answering someone's exact problem (always disclose "Full disclosure: I built this").
  3. Ask for critique ("Trying to figure out if this API makes sense — would love blunt feedback") rather than begging for stars/signups.
