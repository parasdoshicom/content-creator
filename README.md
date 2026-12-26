# content-creator

The operating system behind one LinkedIn practice. Verified follower snapshot, Buffer Insights, Fri Dec 25, 2026 about 8:26 PM PT:

- 20,459 LinkedIn followers
- 7-day pace Dec 18 to Dec 25, 2026: 20,301 to 20,459 (+158, 22.6 a day)
- 4,541 remaining over 96 days = 47.3 a day needed for 25,000 by Mar 31, 2027

The Dec 1, 2026 screenshots in `assets/` are dated snapshots from that day, not the current count:

- 614,847 impressions in the past year, up 92% year over year
- 20,060 followers, up 7,889 / 58% year over year
- an 18-week posting streak, Top 11% on Buffer
- about $45K, plus or minus $15K, of estimated earned media value

That dollar figure is what the same reach would cost as paid LinkedIn ads at a senior B2B / tech rate of $50 to $100 per 1,000 impressions. It is an estimate. It is not revenue.

Next milestone: 25,000 LinkedIn followers by the end of Q1 2027 (March 31, 2027). The evening report prints the gap. Frozen baseline remains 2,327 impressions / 16 reactions plus comments.

One agent drafts. You approve the exact text. Buffer is the only way a post goes live.

The loop is self-improving. The agent picks tactics, slots, formats, and lineups from results. You approve exact drafts and slots. Hook options come from a library scored on 93 posts. Drafts are edited against a top-posts rubric. A saveable one-screen reference visual kit renders 1080x1350 frames. Heavy ranking and drafting can offload to local Codex (`codex` 0.177.4). Hitting growth and content goals is priority #1: if Codex errors, hits quota, or regresses quality, the agent falls back at once to direct ranking and drafting.

**Visual explainer:** [parasdoshicom.github.io/content-creator](https://parasdoshicom.github.io/content-creator/)

**Voice checker:** [github.com/parasdoshicom/your-voice](https://github.com/parasdoshicom/your-voice). In that repo, run `./scripts/install.sh`, then add your own profile.

Offline copy of the explainer, images included: [docs/head-of-social-standalone.html](docs/head-of-social-standalone.html).

## Quickstart

You need a persistent agent (Grok Bot, Claude, or Cursor) with a workspace, a Buffer account, and the your-voice repo.

1. **Start one agent and keep its memory.** Give it a workspace that survives the chat: your profile, your rules, your workstreams. Point it at this repo. One agent holds Buffer. Do not split publishing across bots.
2. **Install the skills and your voice.** Copy `skills/` into the agent's skill path. Install [your-voice](https://github.com/parasdoshicom/your-voice) with `./scripts/install.sh` and write your own profile. The drafter runs your-voice before you see a draft.
3. **Connect Buffer as drafts only.** Every draft create or edit uses `saveToDraft: true` and leaves `mode` and `dueAt` empty. A queue slot can auto-publish, so an unapproved draft stays unscheduled. Changes to the reviewed draft version, channel or slot require new approval. Where scheduling is separately authorized, use the [slot skill](skills/buffer-slot-scheduler/SKILL.md).
4. **Connect reads directly.** X, GitHub, Wispr Flow or your own voice notes, Gmail (read), Calendar. Intelligence is direct. Publishing is not. Do not put a logged-in browser on your main LinkedIn account. Why: [docs/judgment-layer-buffer-vs-direct.md](docs/judgment-layer-buffer-vs-direct.md).
5. **Freeze a baseline.** Copy [baseline/frozen-baseline-template.md](baseline/frozen-baseline-template.md) into your private workspace and fill it from last month's posts (aim for 19, at least 10). Median impressions and median reactions plus comments. Write it once. Score new posts as multiples. An idea is proven at 2x twice or 3x once.
6. **Turn on routines a few at a time.** The full set of 32 is in [routines/catalog.md](routines/catalog.md). Start with the morning brief, the X bookmarks + Wispr Flow idea sync, the news radar, the comment sweep, the Comment Score push, the 50k reply targets, the 2-hour stall check, the evening scorecard, and the Sunday review. Each routine stays quiet when nothing changed.
7. **Keep the gate.** Two fresh-context reviewers, then you. Prompts: [docs/adversarial-reviewers.md](docs/adversarial-reviewers.md). The drafter does not grade its own draft.

## Repo map

- [index.html](index.html) is the GitHub Pages explainer
- [assets/](assets/) holds the three Dec 1, 2026 screenshots the page loads
- [skills/head-of-social/SKILL.md](skills/head-of-social/SKILL.md) is firm rules versus revisable tactics
- [skills/social-draft-pipeline/SKILL.md](skills/social-draft-pipeline/SKILL.md) runs voice, hook, and image checks before you see a draft
- [skills/buffer-slot-scheduler/SKILL.md](skills/buffer-slot-scheduler/SKILL.md) picks a free slot and will not schedule without approval
- [skills/linkedin-reply-targets/SKILL.md](skills/linkedin-reply-targets/SKILL.md) finds reply targets without a logged-in LinkedIn browser
- [skills/transcript-intake/SKILL.md](skills/transcript-intake/SKILL.md) refuses a cut-off transcript
- [playbook/hook-library-summary.md](playbook/hook-library-summary.md) is the empirical hook findings from 93 posts
- [playbook/top-posts-editing-rubric.md](playbook/top-posts-editing-rubric.md) is the editing checklist from the top posts
- [playbook/saveable-reference-visual/](playbook/saveable-reference-visual/SPEC.md) is the 1080x1350 reference visual kit
- [tools/codex_draft_loop.py](tools/codex_draft_loop.py), [tools/performance_brief.py](tools/performance_brief.py), and [tools/readability.py](tools/readability.py) are the local drafting, brief, and grade-level tools
- [routines/README.md](routines/README.md) and [routines/catalog.md](routines/catalog.md) are the 32 routines, by cadence
- [baseline/frozen-baseline-template.md](baseline/frozen-baseline-template.md), [baseline/snapshots.csv](baseline/snapshots.csv), and [baseline/idea-ledger.csv](baseline/idea-ledger.csv) are the scoreboard. Snapshots are the 24-hour, 72-hour, and 7-day reads. The ledger copies those rows. It does not use whatever Buffer shows on Sunday.
- [docs/judgment-layer-buffer-vs-direct.md](docs/judgment-layer-buffer-vs-direct.md) is the publishing air gap
- [docs/adversarial-reviewers.md](docs/adversarial-reviewers.md) is the two reviewer prompts
- [docs/tactics-changelog.md](docs/tactics-changelog.md) is where the Sunday review logs a tactic change
- [docs/visual-explainer-notes.md](docs/visual-explainer-notes.md) is the section-by-section narrative and sources
- [docs/head-of-social-standalone.html](docs/head-of-social-standalone.html) is the one-file offline explainer

## GitHub Pages

The hosted page is [https://parasdoshicom.github.io/content-creator/](https://parasdoshicom.github.io/content-creator/).

`index.html` sits at the repo root and loads `assets/`. Relative image paths work on project Pages. If the URL 404s, open Settings, Pages, and deploy from the `main` branch, folder `/ (root)`. This repo also includes [.github/workflows/pages.yml](.github/workflows/pages.yml), which publishes the same files with GitHub Actions after a push to `main`.

## What stays with you

What ships, when it ships, and the firm rules: privacy, truth, and approvals. The Sunday review may edit hooks, CTAs, formats, timing, and experiments. It logs the change. The firm half stays as you wrote it.
