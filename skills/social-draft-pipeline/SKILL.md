---
name: social-draft-pipeline
description: >-
  Use before showing <YOUR_NAME> any social draft. Runs the your-voice check,
  strips AI tells, picks hooks from the library, and checks that images and
  names are real.
---

# Social draft pipeline

Run this after the draft exists and before the operator sees it. The full rules live in [head-of-social](../head-of-social/SKILL.md). This file is the last pass.

Drafting and follow-up revisions may run in local Codex (`codex` 0.177.4 or newer): save the packet (`brief.md`, sources, your-voice, recent posts, overlap pool, `feedback.md` for edits) and run `python3 tools/codex_draft_loop.py <packet>`. Codex drafts the channel versions. The final two reviews stay separate fresh Codex calls that did not write the draft. Read `codex-loop/latest-summary.md`. Hitting the content goal outranks saving tokens. If Codex errors, hits quota, or regresses voice, draft in this agent instead. Steps 1-6 below still apply.

1. Run [your-voice](https://github.com/parasdoshicom/your-voice) on the draft (`<YOUR_VOICE_PROFILE>`). Remove AI tells: hedges, triplets, em dashes, hype words, and "not X, but Y" filler. Say that the check ran.
2. Then run the voice-match pass from head-of-social: 10 of the operator's real posts, including 2 or 3 below the frozen baseline. Match length and rough edges. Add no new fact.
3. Images. Illustrations are calm and text-free: no flowcharts, no decorative diagrams, no embedded words. Charts of real data are allowed: readable labels, numbers from a named source, nothing invented. Screenshots must be real artifacts. A saveable one-screen reference visual uses [playbook/saveable-reference-visual/](../../playbook/saveable-reference-visual/SPEC.md) and content from the operator's own posts only. Default frame 1080x1350, checked at 360px wide, with 1 or 2 sentences of alt text.
4. Every name and mention in the copy is filled in and accurate. No blanks for the operator to complete. No employer, colleague, or private-call name.
5. Hooks and editing: pick the 3 hook options from [playbook/hook-library-summary.md](../../playbook/hook-library-summary.md) and edit against [playbook/top-posts-editing-rubric.md](../../playbook/top-posts-editing-rubric.md) (head-of-social section 10e). Record `Hook: <pattern> | reference <date> <metric> | counter-pattern yes/no`. Run [tools/readability.py](../../tools/readability.py).
6. Only then show the draft and the image, with its manifest (exact text, first comment, links, channel, asset version) and both reviewers' PASS on that same manifest hash. Do not publish, schedule, or enqueue. Approval is a separate turn, covers that manifest only, and is the exact text the operator accepts. Any change goes back to both reviewers and needs new approval.
