---
name: buffer-slot-scheduler
description: >-
  Use before a Buffer draft gets a time slot. Picks a free slot on every
  channel. Requires separate approval of draft version, channel and exact slot before any authorized scheduling.
---

# Buffer slot scheduler

Slot picking is allowed anytime. Scheduling is not. The publishing gate in [head-of-social](../head-of-social/SKILL.md) wins if this file and that one ever disagree.

1. Query the Buffer queue for the target dates on every connected channel, not one. `list_posts` can return empty if you pass a date filter or several statuses at once. Query one status at a time, with no date filter, and filter locally.
2. Pull Buffer's best-time hints per channel. Treat them as a hint. The operator's spacing rule wins: `<YOUR_POSTS_PER_WEEK>` posts on LinkedIn (default 4 or 5), 24 to 36 hours apart, never two in one day.
3. Skip any day and channel that already has a scheduled or sent post. "Next open slot" means the next open day, not a second post on a busy day.
4. Respect the plan cap. Buffer's free plan queues 10 posts per channel (`<YOUR_BUFFER_QUEUE_CAP>`). At the cap, stop and report. Do not delete a post to make room.
5. Before scheduling, check a private approval record for each channel. It must identify the exact draft the operator saw, including the text, links, assets and any first comment in the proposal, both reviewer passes for that version and channel, and the operator's approval of the version, channel and exact slot with timezone. One approval can cover multiple channels when it unambiguously refers to each complete version and slot already shown to the operator. Hold any channel without that record or separate scheduling authority and show what is missing. If a condition applies across channels, hold all affected channels unless the workflow can satisfy it. If an authorized draft write is requested, use `saveToDraft: true` and omit `mode` and `dueAt`.
6. With exact approval, read the target draft and queue again. Confirm the text, links, assets, any proposed first comment, channel and slot match the approval record and the post is not already scheduled. Keep the approved copy as-is when scheduling. Any change or ambiguous duplicate stops the action for review. Keep any existing scheduled version as-is while a proposed edit is in review. If every condition is satisfied and the workflow has separate scheduling authority, schedule the exact approved draft once on that channel at that slot.
7. Read back after completion or timeout. A matching post is already scheduled. Retry only when a successful read verifies there is no match, the prior attempt has reached a known terminal state, and approval is still valid. Hold ambiguous outcomes. Return the post ID, channel, scheduled time and read time only after exactly one match is visible.

Example: The operator approves sharing a displayed post across channels. You propose a second version that drops its closing question. Keep the second version in draft until both reviewers pass the exact copy for its channel and the operator approves that version, channel and slot. The first version can proceed only when its own record is complete.
