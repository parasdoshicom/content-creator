# Routines

32 active routines. Two more exist in the design and stay paused, so the full shelf is 34. Prompts are in [catalog.md](catalog.md). Each one is written to paste into a scheduler on Grok Bot, Claude, or Cursor.

The explainer draws some of these as a single pill. The 50k reply shortlist runs twice, morning and afternoon. The comment sweep and the Comment Score push are separate passes. Outliers and trend alerts stay one routine. Add the evening pair, the seven weekday loops, and the monthly recycler, and the count is 32.

Run a few before you run all of them. A good first week:

1. Good Morning brief
2. Daily idea sync (X bookmarks and Wispr Flow)
3. Data and AI news and trend radar
4. Comment sweep
5. Comment Score push
6. 50k LinkedIn reply targets (morning, then afternoon once the morning one stays useful)
7. 2-hour stall check
8. Daily fixed-age snapshot (routine 19). It has to run on the days a post turns 24 hours, 72 hours, and 7 days old, or Sunday has no number to score.
9. Evening scorecard
10. Sunday review

## Shared rules

Every prompt already includes these. They match [the head-of-social skill](../skills/head-of-social/SKILL.md).

- Draft only. Buffer writes use `saveToDraft: true` and omit `mode` and `dueAt`.
- Never comment, react, follow, or message. You post those yourself.
- Never open LinkedIn while logged in.
- If nothing material changed, the only output is `QUIET`.
- No invented numbers. No employer names. No private names.
- Reuse earlier reply suggestions for the same comment or mention permalink or provider ID when the private surfaced-items log is available and the wording still fits. A missing log is a coverage gap. Include the URL in the private handoff when you cannot record the item. Include wording only for a reply eligible for drafting.
- Hitting growth and content goals is priority #1. Saving token usage is secondary.
- Raw fetching stays in the coordinating agent. Seven heavy routines may offload ranking, deduplication, and reply or draft generation to one local Codex call (`codex` 0.177.4 or newer): Daily LinkedIn reply targets, Network boost picks, Reddit ICP pain points, Niche outlier hunt, Substack notes drafts, Cross-post LinkedIn winner, and Evening report. Schedules stay unchanged. If Codex errors, hits quota, or regresses quality, fall back at once to direct ranking and drafting.
- Leave `2-hour stall check`, `Post momentum check`, `pre-publish-qa`, and `Mentions and risk sentry` on the direct path.
- Same-day plus prior-day deduplication applies to LinkedIn reply targets PM, Network boost picks, Niche outlier hunt, and Accounts to follow. Run times stay the same.

## Clock

The reference system runs weekdays from 7:05 AM through 8:16 PM Pacific. Move the clock to `<YOUR_TIMEZONE>`. Keep the order: brief, then inputs, then drafts, then the post-time checks, then the evening numbers.

Weekly routines are one per day, Monday through Sunday. The monthly recycler runs on the 1st.

## Paused on purpose

- **Calendar sync**, as its own ping. The morning brief already reads the day. A second ping was noise.
- **Second-wave timer**, as its own ping. Routine 19 already writes the 24-hour snapshot.

Leave both off until a Sunday review shows a real gap. Turning them on means editing [the changelog](../docs/tactics-changelog.md), not just enabling a cron.
