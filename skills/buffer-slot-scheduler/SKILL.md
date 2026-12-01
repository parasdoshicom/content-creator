---
name: buffer-slot-scheduler
description: >-
  Use before a Buffer draft gets a time slot. Picks a free slot on every
  channel and schedules only after <YOUR_NAME> approves the exact text.
---

# Buffer slot scheduler

Slot picking is allowed anytime. Scheduling is not. The publishing gate in [head-of-social](../head-of-social/SKILL.md) wins if this file and that one ever disagree.

1. Query the Buffer queue for the target dates on every connected channel, not one. `list_posts` can return empty if you pass a date filter or several statuses at once. Query one status at a time, with no date filter, and filter locally.
2. Pull Buffer's best-time hints per channel. Treat them as a hint. The operator's spacing rule wins: `<YOUR_POSTS_PER_WEEK>` posts on LinkedIn (default 4 or 5), 24 to 36 hours apart, never two in one day.
3. Skip any day and channel that already has a scheduled or sent post. "Next open slot" means the next open day, not a second post on a busy day.
4. Respect the plan cap. Buffer's free plan queues 10 posts per channel (`<YOUR_BUFFER_QUEUE_CAP>`). At the cap, stop and report. Do not delete a post to make room.
5. If the operator has not approved this exact text in this turn, save a draft with `saveToDraft: true` and omit `mode` and `dueAt`. Stop.
6. If they have approved this exact text, schedule that string on each intended channel at the chosen time. Do not "clean up" wording on the way in.
7. Read the queue back. Confirm the post exists once, at the expected time, on each channel. Report any mismatch, including a draft that picked up a time you did not set.
