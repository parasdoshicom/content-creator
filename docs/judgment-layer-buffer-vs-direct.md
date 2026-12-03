# Judgment layer: Buffer versus direct writes

Direct browser automation is a good lab. It is a bad door onto a real LinkedIn account.

The reference system tried a zero-human setup (OpenClaw): an agent, platform APIs, and a headless browser, posting with no human in the loop. The accounts were banned. That was acceptable there, because the accounts were throwaways. A ban cost a test, not a decade of writing and a real audience.

A main account fails that test. One ban costs more than any time the agent saves. Three failures show up together:

1. A single bad automation pattern can lock the account.
2. Unofficial or narrow APIs churn credentials across LinkedIn, X, Substack, and Threads. You end up maintaining five logins so the agent can push one post.
3. A bad run does not sit in a draft. It posts live, to everyone.

Buffer is the air gap. It speaks to those networks through its own official API. The agent never holds a LinkedIn login. The human approves the exact text. Any later edit voids that approval.

## What the agent may touch

| | Public | Private |
| --- | --- | --- |
| Read | Direct, no login. X's API and a logged-out LinkedIn URL used as a 2-hour weak signal. | Direct. GitHub, Wispr Flow, Gmail read, Calendar, X bookmarks. |
| Write | Buffer, then your approval, then the network. | Draft cards you send yourself (Gmail, X). The agent does not press send. |

Passed on, on purpose:

- Direct platform writes. Buffer is the control plane.
- Auto-posting. Draft only, and you approve the exact text.
- A rolling average as the only bar. Freeze a baseline. Keep the rolling last-10 as a drift check.
- The drafter grading itself. Two fresh-context reviewers, then you.
- Status pings on a timer. Quiet unless something changed.

## The Buffer gate

One agent holds the Buffer connection. Everyone else stays read-only.

Every draft create or edit uses `saveToDraft: true` and omits `mode` and `dueAt`. Buffer's default queue can attach a time and publish it. An unscheduled draft cannot.

Where separately authorized, scheduling happens in a later turn through [the slot skill](../skills/buffer-slot-scheduler/SKILL.md) after you approve the exact reviewed draft version, channel and slot with timezone. The workflow reads the queue before any retry and reports the verified receipt. It does not say "live" because the call returned.

Buffer also returns the numbers the loop needs: impressions, reactions, comments, and Comment Score (speed in the first two hours, reply rate, consistency). Those reads stay on the official API. They are not a reason to open LinkedIn while logged in.

`list_posts` lies if you filter by date or ask for several statuses at once. Query one status, skip the date filter, and filter locally.

## What "logged-out LinkedIn" is for

The 2-hour stall check may open the public URL of a post that is already live. No cookies, no logged-in browser. Reactions on that page are a weak signal. Pair them with the native impression count when you have it. The check flags a stall. It does not delete the post. Delete stays your call. The rule is in [the head-of-social skill](../skills/head-of-social/SKILL.md) and the routine is in [the catalog](../routines/catalog.md).

## What this leaves you

The agent can be aggressive about reading. It drafts, scores, and proposes. Three calls stay human: what ships, when it ships, and the firm rules. Reviewer prompts for the quality gate: [adversarial-reviewers.md](adversarial-reviewers.md).
