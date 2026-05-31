# Google Sheets templates

Create **two** spreadsheets (or two tabs). Headers are in the matching `.csv` files.

## Articles sheet — tab name: `Articles`

| Col | Header | Notes |
|-----|--------|-------|
| A | Date | run date (YYYY-MM-DD) |
| B | Bucket | AI Breakthrough · Agentic Systems · Quantum / Physics · Future Tech · Wildcard |
| C | Title | the article/post title |
| D | Author | `@handle` |
| E | Summary | starts with `Article — ` or `Post — ` |
| F | Link | `https://x.com/<handle>/status/<id>` |
| G | Why It Matters | one line on why it's worth your time |
| H | **Status** | dropdown: **To Read / Read / Skipped** |

## Comment Posts sheet — tab name: `Comment Posts`

| Col | Header | Notes |
|-----|--------|-------|
| A | Date | run date (YYYY-MM-DD) |
| B | Topic | short topic label |
| C | Author | `@handle` |
| D | Post (brief) | 1-line gist of the post |
| E | Link | tweet URL |
| F | Suggested Comment | your ready-to-use reply angle |
| G | **Status** | dropdown: **To Comment / Commented / Skipped** |

## Formatting to apply once

- **Freeze** row 1; make the header **bold** with a fill color.
- **Data validation (dropdown)** on the Status column, applied to a generous range (e.g. `H2:H2000` / `G2:G2000`) — `ONE_OF_LIST` with the values above, "show dropdown" on.
- **Wrap text** (`wrapStrategy: WRAP`) + top vertical align across the data range, and set column widths (wide for Summary / Why It Matters / Suggested Comment) so long text doesn't overflow into Status.

> ⚠️ Re-apply the Status data validation **after every append** — appended rows are inserted fresh and don't inherit the column's validation.
