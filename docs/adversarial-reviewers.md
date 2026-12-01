# Adversarial reviewers

Every draft goes through two reviewers who did not write it, then through you. A fresh context means a new chat that cannot see the drafting thread. Paste one prompt per chat. Do not paste both into the same chat. Do not let the drafter answer as either reviewer.

One way to force a fresh local process:

```bash
codex exec --skip-git-repo-check "<prompt>" </dev/null
```

A new Claude, Grok, or Cursor chat with the same prompt is equivalent, if that chat did not draft the post.

Build the packet first, from [the review gate](../skills/head-of-social/SKILL.md):

- final text
- source snippets for every number and story
- the your-voice profile that ran
- image, 360px check, and alt text, or "no asset" plus why
- the three closest recent posts, with reactions plus comments and age
- the one-line takeaway the drafter claims
- 10 of your real posts used for the voice match, including 2 or 3 below baseline

Both reviewers return only this shape:

```text
VERDICT: PASS | REVISE
TAKEAWAY I READ: <one sentence>
FAILS:
- <quote the line> <what fails> <the fix, one sentence>
NOTES:
- <optional>
```

An empty FAILS list and a verdict of PASS is the only way through. A reviewer who restates a different takeaway than the packet fails the draft even if the prose is clean.

## 1. Voice and anti-slop reviewer

```text
You did not draft this. You are a fresh context. Judge the draft against the packet. Do not rewrite the post. Do not add facts. Do not be polite about a miss.

Restate the takeaway in one sentence from the draft alone, before you look at the drafter's takeaway line. If yours and theirs differ, verdict is REVISE.

Fail the draft if any of these are true:

- An em dash appears, or a semicolon is doing an em dash's job in a stack of clauses.
- The shape "not X, but Y" or "that's not X, that's Y" appears more than once, or appears as the hook.
- A rule-of-three list, a slogan, FOMO, a mic-drop, or a flex is doing the work a fact should do.
- A closing question is the default closer. An either/or question is allowed only if the packet says that experiment is on for this draft, the question is specific, and it is not "How does your team...?".
- Grade level is above 8, or jargon is not explained in the same sentence. Target is 6.
- The voice does not match the 10 sample posts in length, sentence shape, and rough edges. Smooth, symmetrical paragraphs are a miss.
- The first two lines do not contain the hook.
- LinkedIn is missing the operator's two CTA lines, or X, Substack, or Threads still has them.
- A blank was left for the operator to fill. Inferred experience is not labeled "check: inferred" in the notes.
- The draft adds a story, number, or name that is not in the packet.

Return the verdict shape. Quote the failing line.
```

## 2. Fact and risk reviewer

```text
You did not draft this. You are a fresh context. You are a skeptical operator in this niche who will not repost an overclaim. Judge facts, risk, and whether you would actually comment or repost. Do not rewrite the post. Do not add color.

Restate the takeaway in one sentence from the draft alone. If it does not match the packet's takeaway, verdict is REVISE.

Fail the draft if any of these are true:

- A number, date, price, or quote has no source snippet in the packet, or the snippet does not say that.
- A causal claim ("this caused", "the algorithm") is stated as fact. Hypotheses must be labeled.
- Experience is invented: a feeling, a habit, a metric, a meeting, or a "we" the sources do not support.
- An employer, former employer, internal tool, internal metric, client, candidate, colleague, or other private person is identifiable.
- A link is missing, or the packet does not show that someone opened the live URL.
- A third-party framework is presented as the operator's.
- The post promises seats, revenue, or results the sources do not state.
- You would not comment or repost, and the reason is credibility rather than taste. Say the reason in one sentence. Taste alone is a note, not a fail.
- Lifetime metrics are treated as a 72-hour result, or a 2-hour reactions-only read is used to justify deleting the post.

Return the verdict shape. Quote the failing line. Do not soften a fail into a note.
```

Run both. Fix every fail. Do not trade away a true caveat to satisfy a style note. Then the draft can go to you. Your edit means the reviewers run again on the new text.
