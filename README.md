# X Daily Digest 📰

An autonomous agent that reads X (Twitter) for you every evening and hands you exactly two things:

- **5 articles worth reading** — one in each of five fixed buckets, *preferring real written articles over one-line hot takes*.
- **10 posts worth commenting on** — each with a ready-to-use reply angle.

It writes both lists to two Google Sheets (with a Status tracker you tick off), emails you a clean digest, and runs on a schedule. It is strictly **identify-only** — it never posts, likes, replies, or follows on your behalf. You stay in control of everything that gets said.

> Originally built as a no-code agent on an agent platform. This repo is the **recipe** — the prompts + sheet templates that are the battle-tested core — plus an **optional Python reference implementation** for running it on your own stack.

---

## The five reading buckets

1. **AI research breakthrough** — papers, model releases, lab results, benchmark-shifting work
2. **Using agentic systems better** — frameworks, evals, prompting/tooling, real build lessons
3. **Quantum computing / physics** — quantum hardware & algorithms, fundamental physics
4. **Technologies of the future** — robotics, energy, biotech, space, novel compute, materials
5. **Wildcard** — anything excellent across science / AI / tech / wealth

## What a run does

0. **Dedup** — read the link columns already in both sheets; never resurface anything logged on a previous day.
1. **Scan X** — several recent-search queries per bucket + the home timeline, plus *article-biased* queries (`url:substack.com`, `url:arxiv.org`, `url:medium.com`, and cues like "essay", "deep dive").
2. **Select** — 5 reads (one per bucket, articles-first) + 10 comment-worthy posts, each with a suggested angle. Filter out spam/promo.
3. **Write sheets** — append rows; leave `Status` blank (it's *your* tracker).
4. **Re-assert the Status dropdown** — appended rows lose data validation, so re-apply it every run (see Gotchas).
5. **Email** — a clean HTML digest, subject `<YYYY-MM-DD> - Your X feed`.

## Repo layout

```
x-daily-digest/
├── prompts/
│   ├── system_prompt.md       # the agent's durable identity + standards
│   └── daily_run_prompt.md    # the per-run, step-by-step workflow
├── sheets/
│   ├── TEMPLATE.md            # schema, dropdown values, formatting notes
│   ├── articles.csv          # header row for the Articles sheet
│   └── comment_posts.csv     # header row for the Comment Posts sheet
├── reference/
│   ├── x_daily_digest.py     # standalone Python port (UNTESTED reference)
│   ├── requirements.txt
│   └── .env.example
├── LICENSE
└── README.md
```

---

## Option A — Run it as a no-code agent (recommended; this is the tested version)

1. Connect **X (Twitter)**, **Google Sheets**, and **Gmail** to your agent.
2. Create two Google Sheets from `sheets/` (Articles + Comment Posts), each with the Status dropdown.
3. Paste `prompts/system_prompt.md` as the agent's **system prompt**.
4. Schedule `prompts/daily_run_prompt.md` to run **once daily** (e.g., 20:15 your local time).
5. Replace the placeholders — `<ARTICLES_SHEET_ID>`, `<COMMENT_POSTS_SHEET_ID>`, `<YOUR_EMAIL>` — with your own.

## Option B — Run the Python reference (unofficial, **untested**)

```bash
cd reference
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # fill in your keys + IDs
python3 x_daily_digest.py
```

Schedule it with cron, e.g. `15 20 * * *  /path/to/.venv/bin/python /path/to/x_daily_digest.py`.

> ⚠️ The Python port is a faithful but **unverified** reference — the no-code recipe in `prompts/` is the version that actually ran in production. Treat the code as a starting point.

---

## Design choices & gotchas (the interesting part)

- **Identify-only.** The agent reads X and fills your sheets/inbox; it never writes to X. Lower risk, and *you* decide what to actually say.
- **No-repeat.** Before selecting, it reads the link columns already in both sheets and excludes anything seen before — so the digest never repeats itself.
- **Articles-first.** For the reads (especially the AI buckets) it biases hard toward real written articles via `url:` operators + long-form cues, and falls back to a regular post only when there's no real article (and labels it `Post —` vs `Article —`).
- **The Status dropdown drops on append (this one cost a debugging session).** Google Sheets' `append` *inserts fresh rows* that don't inherit a column's data validation — so the dropdown ends up on the empty rows *below* your data. Fix: after every write, re-apply the `ONE_OF_LIST` validation to the Status column range.
- **Sheets by ID — no Drive integration needed.** The agent reaches each sheet by its spreadsheet ID through the Sheets API; it never browses or moves files, so Google Drive access isn't required.
- **Cell overflow.** Long `Summary` / `Why It Matters` text spills over empty neighbors — set `wrapStrategy: WRAP` + sensible column widths so it stays readable next to the Status column.

## Security / redaction

This repo contains **no secrets**. Replace the `<...>` placeholders with your own sheet IDs and email, and keep all API keys in environment variables — never commit them.

## License

MIT — see [LICENSE](./LICENSE).
