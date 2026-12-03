# content-creator

The operating system behind one LinkedIn practice. As of Dec 1, 2026:

- 614,847 impressions in the past year, up 92% year over year
- 20,060 followers, up 7,889 / 58% year over year
- an 18-week posting streak, Top 11% on Buffer
- about $45K, plus or minus $15K, of estimated earned media value

That dollar figure is what the same reach would cost as paid LinkedIn ads at a senior B2B / tech rate of $50 to $100 per 1,000 impressions. It is an estimate. It is not revenue.

Next milestone: 25,000 LinkedIn followers by the end of Q1 2027 (March 31, 2027). From 20,060 on Dec 1, 2026, 4,940 followers remain and 120 days remain, about 41 a day. Recent pace is about 25 a day. The evening report prints that gap.

One agent drafts. You approve the exact text. Buffer is the only way a post goes live.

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
- [assets/](assets/) holds the three screenshots the page loads
- [skills/head-of-social/SKILL.md](skills/head-of-social/SKILL.md) is firm rules versus revisable tactics
- [skills/social-draft-pipeline/SKILL.md](skills/social-draft-pipeline/SKILL.md) runs voice and image checks before you see a draft
- [skills/buffer-slot-scheduler/SKILL.md](skills/buffer-slot-scheduler/SKILL.md) picks a free slot and will not schedule without approval
- [skills/linkedin-reply-targets/SKILL.md](skills/linkedin-reply-targets/SKILL.md) finds reply targets without a logged-in LinkedIn browser
- [skills/transcript-intake/SKILL.md](skills/transcript-intake/SKILL.md) refuses a cut-off transcript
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
