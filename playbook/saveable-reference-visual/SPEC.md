# Saveable one-screen reference visual: spec and template

Built 2026-12-26. Supports a weekly saveable-visual rule: each new draft packet can include at least one non-promo, code-rendered 1080x1350 reference visual built only from the operator's own verified ideas or posts, paired with a stance-first opener.

One renderer, four layouts, fixed sizes, and a phone check. Static first.

## Files

- `render_reference.py`: renders a JSON content file to a 1080x1350 PNG, plus a 360w phone preview. It exits with an error if the content overflows the frame.
- `content.sample.json`: sample checklist marked TEMPLATE SAMPLE, not for posting.

## Use

```
python3 render_reference.py content.json out.png
```

Set `CHROME_PATH` if Chromium is not on `PATH`. The renderer needs Playwright and Pillow.

Layouts (`layout` field):

- `checklist`: 3 to 5 numbered rows, each with a label and one line of explanation.
- `levels`: 3 to 5 stacked levels that widen downward.
- `comparison`: two columns (then vs now, with vs without).
- `decision`: 2 to 4 questions, each with a Yes and a No outcome.

Fields: `kicker` (leave empty for a real post), `title`, `subtitle`, `items` or `columns`, `footer`, `source`, `alt`.

## Rules

1. Content comes only from the operator's own published posts or confirmed ideas. No invented numbers, no synthetic charts, no vendor claims the operator did not make.
2. One idea per frame. Title states the takeaway, not a topic label.
3. Static first. No animation or GIF unless the operator asks for it.
4. Never a promo card. No "comment below" or follow bait on the image.
5. Check the 360w preview: every label readable, no clipping, no overlap.
6. Write 1 to 2 sentences of alt text saying what the visual shows and why.
7. The visual is part of the manifest (immutable asset version). A new render is a new exact version and needs the review gate and the operator's approval like any other asset change.
8. In the reference system, prior image posts had a lifetime median of 911 impressions versus 2,088 for text (original posts), mostly promos. Score a visual week on its own 72h read. Do not assume a lift.
