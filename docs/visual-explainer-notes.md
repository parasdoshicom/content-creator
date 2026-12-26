# Head of Social Media agent: $45K (±$15K) of earned media, one human gate

Content brief for the visual explainer (also `index.html` for GitHub Pages).
Bell AI Fellows · Thursday, Dec 3, 2026 · Paras Doshi · 10 minutes, live demo first.
Same section order as the page. Copy is final; no em dashes; every number is sourced at the bottom.
Follower snapshot updated Dec 25, 2026. Screenshots in `assets/` remain Dec 1, 2026.

---

## 0 · Value (hero)
- **Headline:** $45K (±$15K) of earned media. One agent drafts. I approve every word.
- **Lead:** My LinkedIn posts earned 614,847 impressions in the past year, up 92% year over year. Here is the system behind it, and how you can run it tonight.
- **Figure:** range bar. 614,847 impressions × $50–$100 per 1,000 (senior B2B / tech LinkedIn CPM) = $31K–$61K. Midpoint $45K.
- **Caption:** Estimate: what the same reach would cost as paid LinkedIn ads at senior B2B and tech CPMs. It is not revenue.
- **KPI strip:** 20,459 LinkedIn followers (Dec 25, 2026, Buffer Insights) · Dec 1 screenshots still show 20,060 followers, +7,889 in 365 days (+58%), 614,847 impressions (+92% YoY), and an 18-week posting streak (Top 11% on Buffer)

## A · Why: I have blogged for 16 years. Agents got me writing again.
- **Figure:** 16-year timeline. Blogging, year after year → the pause (manager → executive, a growing family) → back, with agents (18-week streak on the Dec 1 screenshot).
- **Caption:** Writing is not new for me. The time to do it every week was the missing piece. Agents gave that back.
- **Proof:** three screenshots dated Dec 1, 2026 (LinkedIn impressions, LinkedIn followers 365 days, Buffer 18-week streak).
- **Pace bars (Dec 25 snapshot):** 22.6/day vs 47.3/day needed for 25,000 by the end of Q1 2027 (Mar 31, 2027). From 20,459 on Dec 25, 2026 that is 4,541 followers over 96 days. 7-day pace Dec 18 → Dec 25: 20,301 → 20,459 (+158).
- **Line:** The agent posts that gap in my evening report. It does not say "on track" without a dated number from Buffer.

## B · What I tried: Three tries. The first got banned. The second got expensive.
1. **OpenClaw** (zero-human company): full browser automation, zero humans. The accounts got banned. I did not mind: they were throwaway accounts.
2. **Get Stanley** (early user): I loved the structured social media rituals. Price jumped $9.99 → $199 a month (about 20×). Not sustainable for one creator.
3. **Grok Bot + Buffer** (my own, running today): every ritual I used, rebuilt as a scheduled routine. I own the brain, the voice, and the account. A SaaS layer sits between the agent and LinkedIn.
- **Turning point:** My own LinkedIn is not a throwaway account. 16 years of writing. One ban would cost more than any time an agent saves, so I put a SaaS layer between the agent and LinkedIn. On purpose.
- **Line:** Get Stanley priced me out, so I built my own. Same rituals, my own stack.

## B · Judgment layer: The agent reads platforms directly. It never writes to them directly.
- **Figure (difference drawing):**
  - Passed on: Agent → platform APIs + headless browser → LinkedIn, X, Substack, Threads. Risks: (1) one ban loses a 20K account, (2) narrow APIs and credential churn × 5 channels, (3) a bad run posts live to everyone.
  - Chose: Agent → `saveToDraft: true` → Buffer (drafts, 5 channels) → Me (approve exact text) → air gap → LinkedIn, X, Substack, Threads, YouTube (next). Buffer returns metrics + Comment Score.
- **Caption:** Buffer holds drafts, and I approve the exact text. Any edit voids the approval. Only this one bot can touch Buffer.
- **2×2 (reads/writes × private/public):** read·public = direct, no login (X MCP + public API, logged-out LinkedIn URL as a 2-hour weak signal) · read·private = direct (GitHub, Wispr Flow, Gmail read, Calendar, X bookmarks) · write·private = draft cards, I click send (Gmail, X) · write·public = Buffer + my approval.
- **Chose / passed on:** Buffer control plane / direct platform writes · draft-only, I approve exact text / auto-posting · frozen baseline / rolling average only · two fresh-context reviewers / the drafter grades itself · quiet unless something changed / status updates on a timer.
- **Line:** AI stays out of three calls: what ships, when it ships, and the firm rules (privacy, truth, approvals).

## B · The full flow: What I say and read goes in. Posts I approved come out. Lessons go back in.
- Mine (Wispr voice notes, X bookmarks as a high-priority signal, scrubbed repos, call transcripts, saved posts, data + AI news) → Draft (your-voice, 10-post voice match, hook library, top-posts rubric, optional saveable 1080×1350 reference visual, local Codex loop) → 2 reviewers (fresh Codex contexts: skeptical data chief, data + AI creator; mismatch = revise) → Me (approve exact text, any edit voids it, or push back) → Buffer (LinkedIn, X, Substack, Threads; 4–5 posts a week, 24–36h apart) → T+2h check (logged-out public URL + native 2h impressions) → 72h · 7d score vs frozen baseline (2,327 impressions · 16 engagements) → Sunday review edits the head-of-social skill → next drafts.
- Back-and-forth loop: I push back, it revises, repeat.
- Closed loop (Dec 16 and Dec 20): the agent picks tactics, slots, formats, and lineups from results. I approve exact drafts and slots.

## B · What I built it with: Four layers.
- **Connectors:** Buffer MCP (only this bot), X MCP + public X API, Gmail (read + draft cards), Google Calendar, Wispr Flow, GitHub, Codex CLI 0.177.4 (drafting loop and reviewers).
- **32 routines:** weekdays 7:05 AM – 8:16 PM PT, weekly loops Mon–Sun, monthly winner recycle (34 total, 2 paused). Seven heavy routines offload ranking, dedup, and reply or draft generation to one local Codex call. Goal-first guardrail: if Codex fails, fall back at once.
- **Skills:** head-of-social (firm vs revisable), your-voice, social-draft-pipeline, buffer-slot-scheduler, linkedin-reply-targets, transcript-intake.
- **Playbook and tools:** hook library from 93 posts, top-posts editing rubric, saveable one-screen reference visual kit, `codex_draft_loop.py`, `performance_brief.py`, `readability.py`.
- **Memory:** persistent Linux workspace, durable memory (profile, rules, workstreams), scrubbed source repos, voice notes, frozen-baseline metrics.
- **Figure:** firm rules (fixed: privacy, truthfulness, approval gates) vs revisable tactics (hooks, CTAs, formats, timing, experiments; edited by the Sunday review, logged in `tactics-changelog.md`).

## B · Voice: rules a checker can test, then two readers who never saw the draft.
- Specific · Truthful (no invented stories, numbers, or blanks; inferred lines flagged) · Unsloppy (no em dashes, no "not X, but Y" filler) · Readable (grade ≤ 6, first person) · Channel fit (regular posts drop the generic repost and follow footer; a follow line stays only when tied to a recurring promise) · Rough edges (voice match includes 2–3 below-baseline posts).
- Pipeline: Draft → your-voice → voice match (10 published posts) → hook library + editing rubric → Skeptical CDO + AI creator (fresh Codex contexts) → Me. Mismatch sends it back.
- Public skill: github.com/parasdoshicom/your-voice (`./scripts/install.sh`).

## B · Rituals: Every ritual I loved in Get Stanley, rebuilt: 32 routines on a clock.
- **Morning (weekdays from 7:05 AM PT):** Good Morning brief, data + AI news and trend scan, 50K+ LinkedIn reply shortlist (AM + PM), comment sweep with reply-now drafts, queue gaps + slot health, daily idea sync (X bookmarks, voice notes), draft gardening, pre-publish QA, X reply + quote picks, Hypeman, network boost picks, new people in orbit, opportunity watch, mentions + risk sentry, meetings + shipped work → drafts.
- **T+2h:** early-traction stall check (logged-out public URL + native 2h impressions; normal ~500; under 30% / ~150 flags a stall for operator review; reactions alone are a weak signal; deleting stays with the operator), post momentum check, outliers + trend alerts, LinkedIn winner → X, cross-post LinkedIn winner.
- **Evening (until 8:16 PM PT):** follower growth + pace scorecard, evening report.
- **Weekly:** Mon GitHub scan + Reddit pain points · Tue newsletter → X · Wed repurpose · Thu Substack notes + Reddit · Fri accounts to follow · Sat learn from top creators (1 binding rule) · Sun review vs frozen baseline, edit skill, 5 drafts.
- **Monthly (the 1st):** proven-idea recycler (2× twice or 3× once, after 30+ days rest, winning hook + fresh numbers).
- 32 active, 34 total, 2 paused. Quiet when nothing changed.
- Codex offload (Dec 26): Daily LinkedIn reply targets, Network boost picks, Reddit ICP pain points, Niche outlier hunt, Substack notes drafts, Cross-post LinkedIn winner, Evening report. Untouched: 2-hour stall check, Post momentum check, pre-publish QA, Mentions and risk sentry. Same-day + prior-day dedup on reply targets PM, network boost, niche outliers, and accounts to follow.

## B · Two side effects: news radar and engagement coach.
- **News radar:** X outliers + bookmarks, Reddit pain points, GitHub repos, data + AI news → agent (only what changed) → morning brief → me (post, reply, skip).
- **Engagement coach:** unanswered comments (LinkedIn, X, Threads) + fresh 50K+ creator posts → reply-now, paste-ready one-liners in my voice → I reply myself. Buffer Comment Score: speed in the first ~2h, reply rate, consistency.

## B · The loop: It scores ideas against a frozen bar, then rewrites its own playbook.
- Cycle: Draft → I approve → Buffer ships → score 72h · 7d → idea ledger → Sat: study 2 creators → Sun: edit skill. Firm rules stay fixed in the middle.
- Frozen baseline: 2,327 median impressions, 16 median reactions + comments (October posts, n=19, set Nov 18, never recomputed). Rolling last-10 median runs too; drift over 30% gets flagged.
- Ledger: < 0.5× miss · ≥ 2× win · ≥ 3× hit. Proven = 2× twice or 3× once.
- Binding rules as of Dec 26, 2026: stance-first opener (carried to Jan 2, 2027) and saveable one-screen reference visual for the week of Dec 28 (scored Jan 9, 2027). Role-in-hook and comment-sourced sequel retired as enforced, kept optional. Hook library and editing rubric are permanent drafting steps. Retire a rule after 3 misses.

## B · Rough edges: four problems and the fix for each.
1. Buffer metrics lag ~24h → logged-out public read at 2h (weak signal) + native impressions.
2. AI slop and voice drift → your-voice + 10-post voice match + two fresh-context reviewers.
3. 32 routines, too chatty → quiet unless something changed.
4. Growth is real and behind goal (22.6/day vs 47.3/day to reach 25,000 by Mar 31, 2027) → no fix yet; the system prints the gap every evening.

## Crash course: ten content rules the system enforces.
1. 4–5 LinkedIn posts a week (3 reach, 2 depth). 2. 24–36 hours apart. 3. Hook in the first 2 lines, chosen from the hook library. 4. Stance-first opener while that rule is enforced. 5. Ground it in something you did. 6. One reusable artifact, or a saveable one-screen visual in a visual week. 7. Reply to every comment, fast. 8. Score ideas, not posts. 9. Freeze your baseline. 10. Steal one rule a week; retire it after 3 misses.

## C · Replicate it tonight: github.com/parasdoshicom/content-creator
1. Start one persistent agent with a workspace and durable memory.
2. Install the skills: head-of-social, social-draft-pipeline, your-voice (with your own profile).
3. Connect Buffer as drafts-only (`saveToDraft: true`); one agent only.
4. Connect reads directly: X, GitHub, voice notes, Gmail (read), Calendar. Never a logged-in browser on your main account.
5. Freeze your baseline from last month's posts.
6. Add routines a few at a time: morning brief, comment sweep, T+2h check, evening scorecard, Sunday review. Quiet unless changed.
7. Keep the gate: two fresh-context reviewers, then you approve the exact text.
- **Five rules for builders:** split firm rules from tactics · gate every public write · no self-grading · freeze the baseline · quiet beats noisy.
- **Close:** Judgment and taste can be trained, through shared work and argument. So keep the human on the decisions that matter. (Bell AI Fellowship thesis, applied to one content system.)

## Sources
- Follower snapshot: Buffer Insights, Fri Dec 25, 2026 about 8:26 PM PT. 20,459 followers. 7-day pace Dec 18 → Dec 25: 20,301 → 20,459 (+158, 22.6/day).
- Milestone pace: 25,000 by Mar 31, 2027. From 20,459 on Dec 25, 2026 that is 4,541 followers over 96 days, 47.3 a day.
- Impressions, 365-day growth, and the three screenshots: LinkedIn native analytics and Buffer, Dec 1, 2026. Those screenshots stay labeled Dec 1, 2026.
- Frozen baseline: October 2026 LinkedIn posts (n=19), set Nov 18, 2026. Unchanged.
- Hook library: 93 saved LinkedIn posts, built Dec 26, 2026.
- Earned media value: estimate at $50–$100 CPM, senior B2B / tech LinkedIn; not revenue. Impression base is the Dec 1, 2026 native read.
- Get Stanley pricing: Paras's own subscription experience.
