# Daily run prompt — X Daily Digest

> Schedule this to run once a day (e.g., 20:15 local). Replace `<ARTICLES_SHEET_ID>`,
> `<COMMENT_POSTS_SHEET_ID>`, and `<YOUR_EMAIL>` with your own values.

---

Run today's X Daily Digest (use today's date as the run date).

**0) DEDUP FIRST** — Read existing links so you never repeat past picks: read `Articles!F2:F` (spreadsheet `<ARTICLES_SHEET_ID>`) and `Comment Posts!E2:E` (spreadsheet `<COMMENT_POSTS_SHEET_ID>`). Build an exclusion set of those URLs / tweet IDs and never surface anything already in it.

**1) SCAN X** — Run multiple recent-search queries plus the home timeline. Cover each reading bucket and the comment pool. Prefer the last 24–48 hours; review dozens of candidates; filter out crypto-shilling and promo spam. For the READS, also run article-biased queries using `url:` operators (`url:substack.com`, `url:arxiv.org`, `url:medium.com`) and cues like "essay", "I wrote", "deep dive", "new post" to surface full written articles.

**2) SELECT** — 5 READS, one per bucket (AI breakthrough · agentic systems · quantum/physics · future tech · wildcard), STRONGLY preferring full written articles / long-form, especially for the two AI buckets; fall back to the best substantive post only if no real article exists, and label it. 10 COMMENT POSTS, each with a 1–2 sentence suggested reply angle. Skip anything in the exclusion set; no post in both lists; avoid one author dominating. Identify only.

**3) WRITE SHEETS** (append, never overwrite prior days; leave Status blank):
  - Articles → append to `<ARTICLES_SHEET_ID>`, range `Articles!A1`, 5 rows: `[Date, Bucket, Title, Author, Summary, Link, Why It Matters, Status]`. Begin each Summary with "Article — " or "Post — ". Leave Status empty.
  - Comment Posts → append to `<COMMENT_POSTS_SHEET_ID>`, range `Comment Posts!A1`, 10 rows: `[Date, Topic, Author, Post (brief), Link, Suggested Comment, Status]`. Leave Status empty.

**3b) RE-ASSERT STATUS DROPDOWN (critical)** — `append` inserts fresh rows that LOSE data validation, so the new Status cells won't show the dropdown until you re-apply it. After writing, set data validation on `Articles!H2:H2000` = ONE_OF_LIST ["To Read","Read","Skipped"] and on `Comment Posts!G2:G2000` = ONE_OF_LIST ["To Comment","Commented","Skipped"], with the dropdown UI shown. Never fill Status values yourself.

**4) EMAIL** — Send the digest to `<YOUR_EMAIL>` (a self-send). Subject EXACTLY: "<YYYY-MM-DD> - Your X feed". Body: clean HTML — the 5 reads grouped by bucket (title linked) + the 10 comment posts (linked, each with its suggested angle) + links to both sheets.

**5) FINISH** — Confirm 5 + 10 rows appended, the Status dropdowns re-applied, and the email sent; give a 2–3 line highlight summary. If a sheet is inaccessible or the email send fails, STOP and clearly report which step failed — never create new files or send elsewhere.

REMINDER: Identify only on X. Allowed writes: append to the two sheets, re-apply the Status dropdown, and send the digest email. Never touch Status values. Never repeat a post already logged. Prefer real written articles for the reads, especially on AI.
