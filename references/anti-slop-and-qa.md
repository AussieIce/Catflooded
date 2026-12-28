# Anti-Slop Rules, Copy QA & 100-Point Readiness Rubric

Nothing kills developer or buyer trust faster than AI-sounding marketing fluff. Every asset produced by this skill must pass the Anti-Slop Gate before delivery.

---

## 1. Banned AI Clichés & Empty Hype Words

Delete or replace these on sight (also enforced automatically by `scripts/slop_check.py`):

- **Banned Verbs:** *revolutionize, supercharge, turbocharge, unleash, unlock, elevate, empower, streamline, transform, skyrocket, reimagine, disrupt, harness, leverage (as filler), delve, embark*
- **Banned Adjectives:** *game-changing, groundbreaking, cutting-edge, next-gen, world-class, best-in-class, blazing-fast (without a benchmark), seamless, effortless, robust, holistic, unparalleled, state-of-the-art, innovative, powerful, intuitive*
- **Banned Openers:** *"In today's fast-paced digital landscape..."*, *"Are you tired of...?"*, *"Introducing the future of..."*, *"Say goodbye to X and hello to Y"*, *"Look no further"*
- **Banned Formatting Tells:** Excessive rocket/sparkle emojis (`🚀✨💡🔥🎯`) on every bullet; symmetrical 3-adjective lists ("fast, reliable, and scalable"); bold-label-colon spam on every single line.

---

## 2. "Show, Don't Claim" Rewrite Table

| Slop (FAIL) | Grounded Proof (PASS) |
| :--- | :--- |
| "Blazing-fast performance that supercharges your workflow" | "Parses 100k lines of TypeScript in 48ms on an M2 MacBook (`bench/run.sh`)" |
| "Seamless, effortless developer experience" | "Zero config files. Run `npx mytool init` and get a working endpoint in 15 seconds" |
| "Revolutionary AI-powered solution for modern teams" | "Turns Postgres slow-query logs into exact `CREATE INDEX` PRs automatically" |
| "Best-in-class reliability and security" | "Runs 100% locally with zero outbound network calls; 94% branch test coverage" |
| "Unlock the full potential of your data" | "Export clean Parquet files from Stripe, Postgres, and S3 with one YAML file" |

---

## 3. The 100-Point Marketing Readiness Rubric

Score every README, landing page, or launch kit before shipping. **Target >= 85/100.**

| Category | Weight | What Earns Full Points |
| :--- | :--- | :--- |
| **1. 5-Second Clarity** | 20 pts | A stranger immediately knows *what it is*, *who it's for*, and *what it replaces* above the fold |
| **2. Verifiable Proof** | 20 pts | Real visual/GIF, reproducible benchmark, live demo, or concrete before/after — zero unbacked superlatives |
| **3. Time-to-First-Value** | 15 pts | Copy-paste <=3-command quickstart or instant interactive try with zero unnecessary gates |
| **4. Sharp Differentiation** | 15 pts | Explicit, honest comparison against the status quo and top 2 alternatives (including where alternatives win) |
| **5. Channel Fit & Voice** | 15 pts | Native to the target platform; sounds like a sharp human builder, not a press release; passes `slop_check.py` |
| **6. Conversion & Distribution** | 15 pts | Single clear CTA, custom OG/social preview, UTM tracking, and a concrete sequenced rollout plan |

**Scoring Thresholds:**
- **90–100:** Launch-ready. Ship it.
- **75–89:** Solid foundation, fix the weakest 1–2 categories before major distribution.
- **< 75:** Do not launch yet. Traffic will bounce; fix positioning, proof, or quickstart friction first.

---

## 4. The Skeptic's Audit (Mandatory Before Shipping)

Before finalizing any launch pack, put on a cynical Hacker News / senior buyer hat and answer these 3 questions brutally:
1. **"Why shouldn't I just use `<incumbent>` or a 20-line script?"**
2. **"What looks fake, exaggerated, or suspiciously omitted here?"**
3. **"Where will a distracted visitor drop off in the first 30 seconds?"**

Address every valid critique directly in the README, landing page, or first comment.

---

## 5. Fast A/B Testing Hypotheses (Post-Launch Iteration)

When traffic arrives but conversion lags, test **one high-impact variable at a time**:
1. **Headline Angle:** Pain-led ("Stop debugging flaky CI") vs. Outcome-led ("Cut CI runtime by 68%")
2. **Proof Visual:** Static screenshot vs. 15s animated before/after GIF
3. **CTA Friction:** "Sign up free" vs. "Try live sandbox (no signup)"
4. **Channel Hook:** Technical deep-dive angle vs. Benchmark teardown angle
