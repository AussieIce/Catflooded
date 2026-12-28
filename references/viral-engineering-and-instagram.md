# Viral Post Engineering, Trend Radar & Instagram Growth Playbook

Virality is not luck — it is **pattern recognition + timing + emotional/practical transfer**. Catflooded combines live trend detection (`scripts/trend_radar.py`) with structural post deconstruction (`scripts/viral_deconstructor.py`) so you ship content engineered to travel.

---

## 1. The Anatomy of a Viral Post (Why Posts Break Out)

Every viral post across GitHub, HN, X, Reddit, and Instagram triggers at least **2 of these 5 mechanics**:

| Mechanic | Psychological Trigger | Example Pattern |
| :--- | :--- | :--- |
| **1. Pattern Interrupt (0–2s)** | Breaks scrolling autopilot with an unexpected contrast, number, or visual | *"I deleted 14,000 lines of YAML and replaced it with a 120-line Python script."* |
| **2. Curiosity Gap / Open Loop** | States a sharp outcome without revealing the exact mechanism until line 2 / slide 2 | *"Why 90% of good GitHub repos die at 12 stars (and the 3-minute fix)."* |
| **3. Concrete Proof Shock** | Specific, verifiable number or before/after diff that beats vague claims | *"2,656 -> 310 tokens (-88.3%) — reproducible script in `/bench`."* |
| **4. Identity / Save Trigger** | Useful enough that the reader bookmarks/saves it to look smart or reuse later | *"Save this 7-block README checklist before your next launch."* |
| **5. Constructive Tension / Debate** | Takes a clear, defensible stance against a frustrating status quo | *"Stop building landing pages with 15 badges and zero GIFs."* |

---

## 2. Live Trend-Jacking Workflow (`scripts/trend_radar.py`)

Before drafting a launch post, run the Trend Radar to see what developers and creators are actively upvoting *today*:

```bash
python scripts/trend_radar.py --topic "ai coding agents" --sources hn,github,reddit,devto
```

How to turn a live trend into a breakout post within 2 hours:
1. **Pick a Surging Thread (High Velocity, <24h old):** Look for posts with high `points / age_hours` or `comments / points > 0.4` (indicates active pain/debate).
2. **Extract the Core Pain:** Read the top comments — what are people complaining doesn't exist or is broken?
3. **Bridge With Proof, Not Spam:** Frame your repo/product around that *exact* live conversation ("Everyone is talking about X today — here's the open-source tool I built to fix Y, with real numbers").
4. **Match the Winning Title Structure:** Reuse the *syntax* of top-performing titles (e.g., `"I built X to solve Y"`, `"Show HN: X – plain factual wedge"`, `"How we cut X by Y%"`) without copying content.

---

## 3. Viral Post Deconstruction (`scripts/viral_deconstructor.py`)

Feed any viral post, caption, or thread into `viral_deconstructor.py` to extract:
- **Hook Type & Strength** (number-led, contrarian, before/after, story, question, direct utility)
- **Reading Cadence & Scannability** (sentence length variance, line-break rhythm, punchiness)
- **Trigger Stack** (curiosity gap, proof density, save/share CTA, debate trigger)
- **Reusable Fill-in-the-Blank Blueprint** adapted to your own repo or product.

---

## 4. Instagram Growth & Launch Playbook (Tech, Repos & Products)

Instagram's algorithm ranks posts on **3 weighted signals**:
1. **Sends per Reach (DM Shares)** — #1 signal for reaching non-followers (especially on Reels).
2. **Saves per Reach** — #1 signal for Carousels (educational checklists, before/after breakdowns, code/tool teardowns).
3. **Watch Time / Replays** — #1 signal for Reels (aim for 7–15s loopable demos or 30–45s tight value breakdowns).

### Format A: High-Save Educational Carousel (Best for GitHub Repos & Tools)
- **Dimensions:** `1080x1350` (4:5 portrait — maximizes screen real estate).
- **Slide 1 (Cover):** Bold 4–7 word hook + high-contrast visual + curiosity loop (no wall of text).
- **Slide 2 (The Problem):** Show the ugly status quo or mistake everyone makes.
- **Slides 3–5 (The Proof / Framework):** 1 crisp idea, metric, or terminal visual per slide.
- **Slide 6 (The Reveal):** Introduce your repo/tool + 1-line install command.
- **Slide 7 (Save & Share CTA):** *"Save this for your next launch · Comment `CAT` (or check link in bio) for the free MIT repo."*

### Format B: 15–30s Scroll-Stopping Reel (Best for Live Demos)
- **0–2s (Visual + Text Hook):** On-screen bold caption + immediate motion (terminal running, score jumping from `35/100 -> 98/100`).
- **2–18s (Fast Cuts):** 2–3s per visual beat; zoom in on the exact output so mobile viewers can read it effortlessly.
- **18–25s (Payoff + Loop CTA):** Show the final result + *"Free & open source on GitHub — link in bio."*

### Caption, Hashtags & Conversion Funnel
- **Line 1 (Before "...more"):** Punchy 1-line hook that complements (doesn't just repeat) the visual.
- **Body (3–5 short lines):** Context + 3 concrete bullets + clear single CTA ("Link in bio" or "Comment `REPO` and I'll DM the GitHub link").
- **Hashtags (3–5 hyper-relevant tags, NOT 30 spam tags):** e.g., `#opensource #github #buildinpublic #devtools #indiehacker`.
- **First 30 Minutes Rule:** Reply to every comment quickly to trigger conversation velocity; share the post to your **Instagram Story** with a direct **Link Sticker** pointing to your UTM-tagged GitHub URL.
