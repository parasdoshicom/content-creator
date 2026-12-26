---
name: buffer-slot-scheduler
description: >-
  Use before a Buffer draft gets a time slot. Picks a free slot on every
  channel. Requires separate approval of draft version, channel and exact slot before any authorized scheduling.
---

# Buffer slot scheduler

Slot picking is allowed anytime. Scheduling is not. The publishing gate in [head-of-social](../head-of-social/SKILL.md) wins if this file and that one ever disagree.

1. Query the Buffer queue for the target dates on every connected channel, not one. `list_posts` can return empty if you pass a date filter or several statuses at once. Query one status at a time, with no date filter, and filter locally. Keep a private receipt per query: status, scope, read time in `<YOUR_TIMEZONE>`, success flag, count. Only a verified status or verified empty read counts. On a partial, failed, or unchecked read, stop and report the gap.
2. Pull Buffer's best-time hints per channel. Treat them as a hint. The operator's spacing rule wins: `<YOUR_POSTS_PER_WEEK>` posts on LinkedIn (default 4 or 5), 24 to 36 hours apart, never two in one day.
3. Skip any day and channel that already has a scheduled or sent post. "Next open slot" means the next open day, not a second post on a busy day.
4. Respect the plan cap. Buffer's free plan queues 10 posts per channel (`<YOUR_BUFFER_QUEUE_CAP>`). At the cap, stop and report. Do not delete a post to make room.
5. Before scheduling, check a private approval record for each channel. It must identify the exact version the operator saw (text, links, assets and any first comment, with its sha256), two PASS receipts with empty FAILS from the two independent reviewers on that exact hash for that channel, and the operator's approval of that version, channel and exact slot with timezone. Any adapted body (a Substack copy without the LinkedIn close, an X or Threads cut, a post-review edit) or any added or edited first comment is a new exact version with its own hash: it stays unscheduled (draft only, no `mode` or `dueAt`) until both reviewers pass that hash and the operator approves that version, channel and slot. One approval can cover several channels only when it refers to each complete version and slot already shown to the operator. "Ship it across all channels" after only the LinkedIn text was shown covers LinkedIn only. Before asking for approval, show the exact replacement text for every channel and the two matching reviewer passes. Hold any channel without a complete record or separate scheduling authority and show what is missing. If an authorized draft write is requested, use `saveToDraft: true` and omit `mode` and `dueAt`.
6. With exact approval, read the target draft and queue again. Confirm the text, links, assets, any first comment, channel and slot match the approval record hash and that the post is not already scheduled. Keep the approved copy as-is when scheduling. Any change or ambiguous duplicate stops the action for review. Keep any existing scheduled version as-is while a proposed replacement is in review. A text-only approval never covers another channel, asset or time. Only then schedule the exact approved draft once on that channel at that slot.
7. Read back after completion or timeout. A matching post means it is already scheduled. Retry only when a successful read shows no match, the prior attempt reached a known terminal state, and approval is still valid. Hold ambiguous outcomes. Report the channel, scheduled time and read time only after exactly one match is visible. Keep provider IDs in the private receipt.

Example: the operator approved the displayed LinkedIn post for all channels. The Substack copy that drops the closing question, and the X and Threads cuts, are separate versions: each stays in draft until both reviewers pass its exact copy and the operator approves that version, channel and slot. A later LinkedIn rewrite needs two fresh passes on the new hash before it is offered for approval.
