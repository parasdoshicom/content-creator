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
5. If the designated workflow is not authorized to schedule, or approval does not identify the current reviewed draft version, specific channel and exact slot with timezone, return the proposed slot. If an authorized draft write is requested, use `saveToDraft: true` and omit `mode` and `dueAt`.
6. With exact approval, read the target draft and queue again. Confirm the approved version, assets, channel and slot still match and that the post is not already scheduled. Any change or ambiguous duplicate stops the action for review. If every condition is satisfied and the workflow has separate scheduling authority, schedule the exact approved draft once on that channel at that slot.
7. Read back after completion or timeout. A matching post is already scheduled. Retry only when a successful read verifies there is no match, the prior attempt has reached a known terminal state, and approval is still valid. Hold ambiguous outcomes. Return the post ID, channel, scheduled time and read time only after exactly one match is visible.
