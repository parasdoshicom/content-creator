---
name: linkedin-reply-targets
description: >-
  Find LinkedIn posts worth a reply without logging into LinkedIn. Returns
  paste-ready targets. Never comments.
---

# LinkedIn reply targets

1. Never browse, scroll, or scrape LinkedIn in a signed-in browser. Automated activity on a logged-in account is how real accounts get restricted. A throwaway test account is not a reason to do this on the main one.
2. Use Buffer for the operator's own LinkedIn: the connected channel's posts and Insights, through the Buffer connection. That is an official API read.
3. For other people's fresh posts, use public web search, X posts from people who cross-post, and posts the operator pastes. A logged-out public URL of a post that is already live is allowed as a read. It is a weak signal for early traction, not a source of a reply target list.
4. Public search lags LinkedIn by about a week. Say so. Do not present a stale post as if it were from today.
5. Default floor: authors at or above `<YOUR_MIN_FOLLOWERS>` (start at 50,000). This is a hypothesis. Only include posts you actually opened and read.
6. Return URL, author, post date in `<YOUR_TIMEZONE>`, and why a reply is worth it. Add a paste-ready comment only when the caller asked for one, in the operator's voice, about 40 words, evidence first, no "great post". Never post or comment yourself.
