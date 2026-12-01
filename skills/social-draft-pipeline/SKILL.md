---
name: social-draft-pipeline
description: >-
  Use before showing <YOUR_NAME> any social draft. Runs the your-voice check,
  strips AI tells, and checks that images and names are real.
---

# Social draft pipeline

Run this after the draft exists and before the operator sees it. The full rules live in [head-of-social](../head-of-social/SKILL.md). This file is the last pass.

1. Run [your-voice](https://github.com/parasdoshicom/your-voice) on the draft (`<YOUR_VOICE_PROFILE>`). Remove AI tells: hedges, triplets, em dashes, hype words, and "not X, but Y" filler. Say that the check ran.
2. Then run the voice-match pass from head-of-social: 10 of the operator's real posts, including 2 or 3 below the frozen baseline. Match length and rough edges. Add no new fact.
3. Images. Illustrations are calm and text-free: no flowcharts, no decorative diagrams, no embedded words. Charts of real data are allowed: readable labels, numbers from a named source, nothing invented. Screenshots must be real artifacts. Default frame 1080x1350, checked at 360px wide, with 1 or 2 sentences of alt text.
4. Every name and mention in the copy is filled in and accurate. No blanks for the operator to complete. No employer, colleague, or private-call name.
5. Only then show the draft and the image. Do not publish, schedule, or enqueue. Approval is a separate turn, and it is the exact text the operator accepts.
