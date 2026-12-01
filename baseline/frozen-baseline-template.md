# Frozen baseline (template)

Copy this file into your private workspace as `frozen-baseline.md`. Fill it once. After you write the medians, do not recompute them and do not overwrite them. Later lifetime counts will keep growing. New posts go in [idea-ledger.csv](idea-ledger.csv) and in a separate same-age snapshot file.

The reference system (public explainer, set 2026-11-18) froze LinkedIn at **2,327 median impressions** and **16 median reactions plus comments**, from 19 posts in a single calendar month. Those numbers are an example of a finished freeze. They are not your bar.

## How to freeze

1. Pick one channel. LinkedIn first. Record the Buffer channel in your private notes, not in a public repo.
2. Pick a window of posts you already sent. One calendar month is the default. You want at least 10 posts with impressions, reactions, and comments. Nineteen is the size this system was tuned on. If the month has fewer than 10, use the earliest 20 posts that have all three metrics, and write that exception at the top of your file.
3. Pull sent posts from Buffer, read-only, one status at a time, no date filter, `includeMetrics: true`. Filter to the window locally. Write the fetch time in `<YOUR_TIMEZONE>`.
4. Sort impressions. With 19 posts the median is the 10th value. With an even count, average the two middle values and say you did that.
5. Reactions plus comments (RC) is one column. Sort it the same way and take the median.
6. Record the lifetime-versus-age caveat. A freeze taken weeks after publish includes accumulation past the first day. Do not treat your frozen impression median as a 72-hour bar. From here on, score new posts at a fixed age: 24 hours for a same-day read, 72 hours for the weekly score, 7 days as the second score. Keep those reads in a snapshot file. Do not edit the medians above to "update" them.

## Worksheet

Channel: `<YOUR_CHANNEL>`
Window: `<YOUR_WINDOW_START>` through `<YOUR_WINDOW_END>` (`<YOUR_TIMEZONE>`)
n = `<YOUR_N>`
Fetch time: `<YOUR_FETCH_TIME>`

- Median impressions: `<YOUR_MEDIAN_IMPRESSIONS>`
- Median RC: `<YOUR_MEDIAN_RC>`
- 2x impressions: `<YOUR_MEDIAN_IMPRESSIONS>` times 2
- 3x impressions: `<YOUR_MEDIAN_IMPRESSIONS>` times 3

| Sent | Age at fetch | Impressions | Reactions | Comments | RC | Opening (your words, trimmed) |
| --- | --- | ---: | ---: | ---: | ---: | --- |
| | | | | | | |

Sorted impressions: `<list them>`
Sorted RC: `<list them>`
Which row is the median, and why (the Nth value): `<one line>`

## How to score a new post

Compare impressions to the frozen median using a row from [snapshots.csv](snapshots.csv). Routine 19 writes that file once per post per band (`24h`, `72h`, `7d`) while the post is still inside the band. Sunday scoring reads the `72h` row, and the `7d` row when it exists. Keep the band on the ledger row.

Do not score a post from the Buffer total on review day. A Monday post opened again on Sunday is about six days old. That total is not the 72-hour number. If the snapshot row is missing, mark the band missed. Do not backfill it from the later total.

| Multiple | Label |
| --- | --- |
| 3x or more | hit |
| 2x to under 3x | win |
| 0.5x to under 2x | normal |
| under 0.5x | miss |

An **idea** is proven when posts of that same idea hit **2x twice** or **3x once**. Score the idea, not a single post's luck. Proven ideas may return after 30 days or more of rest: same winning hook, every number refreshed, no second idea added, at most one recycled idea in a day. The duplicate check in the head-of-social skill still applies.

Also compute the rolling median of the last 10 sent posts at the same fetch. If that rolling impression median sits more than 30% below the frozen median, flag the slide in the Sunday review. Part of a gap is age when the last 10 include posts only a day old. Say so. Still do not recompute the frozen numbers.

## What not to put in the public copy of this file

Buffer organization ids, channel ids, post ids, private URLs, and other people's names. Keep the freeze's proof in your private workspace. The public template stays a blank worksheet plus the method.

## Reference freeze, for the arithmetic only

October 2026, LinkedIn, n=19, fetched 2026-11-18. Median impressions 2,327 (the 10th of 19). Median RC 16. Those posts were already weeks old, so the freeze is a lifetime median. Same-age 72-hour reads of a lifetime freeze sit lower. That is why 2,327 is not a 72-hour bar. Use the shape of this note. Use your own counts.
