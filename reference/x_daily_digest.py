#!/usr/bin/env python3
"""
X Daily Digest — standalone reference implementation.

⚠️  UNTESTED REFERENCE. The production version of this workflow ran as a no-code
agent (see ../prompts/). This file is a faithful port for people who want to run
it on their own stack, but it has NOT been executed end-to-end. Treat it as a
starting point: read it, adapt it, test it.

Pipeline (mirrors prompts/daily_run_prompt.md):
  0. dedup    – read link columns already in both sheets
  1. scan     – X recent-search across buckets + article-biased queries
  2. select   – an LLM picks 5 reads (articles-first) + 10 comment posts
  3. write    – append rows to the two sheets
  3b. validate– re-apply the Status dropdown (appended rows lose validation)
  4. email    – send the HTML digest to yourself via Gmail
"""

import os
import json
import base64
import datetime as dt
from email.mime.text import MIMEText

import requests
from dotenv import load_dotenv
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
import anthropic

load_dotenv()

X_BEARER = os.environ["X_BEARER_TOKEN"]
ARTICLES_SHEET_ID = os.environ["ARTICLES_SHEET_ID"]
COMMENTS_SHEET_ID = os.environ["COMMENT_POSTS_SHEET_ID"]
RECIPIENT = os.environ["RECIPIENT_EMAIL"]
ANTHROPIC_MODEL = os.environ.get("ANTHROPIC_MODEL", "claude-sonnet-4-6")
TODAY = dt.date.today().isoformat()

# Recent-search query per reading bucket. Tune freely.
BUCKET_QUERIES = {
    "AI Breakthrough": '(LLM OR "AI model" OR arxiv OR benchmark) (paper OR research OR release OR breakthrough) -is:retweet -is:reply lang:en has:links',
    "Agentic Systems": '(agentic OR "AI agent" OR "multi-agent" OR "tool use" OR "context engineering") (framework OR eval OR lesson OR "deep dive") -is:retweet -is:reply lang:en',
    "Quantum / Physics": '("quantum computing" OR qubit OR "error correction" OR superconducting OR physics) -is:retweet -is:reply lang:en has:links',
    "Future Tech": '("humanoid robot" OR robotics OR fusion OR biotech OR "brain-computer" OR space) -is:retweet -is:reply lang:en has:links',
    "Wildcard": '("scientific breakthrough" OR neuroscience OR longevity OR "venture capital" OR markets) -is:retweet -is:reply lang:en has:links',
}
# Extra article-biased sweeps (mostly for the AI buckets).
ARTICLE_QUERIES = [
    '(AI OR LLM OR agents) (url:substack.com OR url:arxiv.org OR url:medium.com) -is:retweet lang:en',
    '(AI OR agents) (essay OR "I wrote" OR "deep dive" OR "new post") -is:retweet -is:reply lang:en',
]
COMMENT_QUERY = '(AI OR LLM OR agents OR quantum OR robotics OR startup OR investing) ("hot take" OR "unpopular opinion" OR "what do you think" OR predict OR "change my mind") -is:retweet lang:en'

X_SEARCH_URL = "https://api.twitter.com/2/tweets/search/recent"


def x_search(query, max_results=25):
    """Return a list of normalized candidate dicts for a query."""
    params = {
        "query": query,
        "max_results": max(10, min(max_results, 100)),
        "tweet.fields": "public_metrics,created_at,author_id,lang",
        "expansions": "author_id",
        "user.fields": "username,verified,public_metrics",
    }
    r = requests.get(X_SEARCH_URL, params=params,
                     headers={"Authorization": f"Bearer {X_BEARER}"}, timeout=30)
    r.raise_for_status()
    data = r.json()
    users = {u["id"]: u for u in data.get("includes", {}).get("users", [])}
    out = []
    for t in data.get("data", []):
        u = users.get(t.get("author_id"), {})
        handle = u.get("username", "unknown")
        pm = t.get("public_metrics", {})
        out.append({
            "id": t["id"],
            "handle": handle,
            "text": t.get("text", "").replace("\n", " ").strip(),
            "likes": pm.get("like_count", 0),
            "reposts": pm.get("retweet_count", 0),
            "created_at": t.get("created_at", ""),
            "url": f"https://x.com/{handle}/status/{t['id']}",
        })
    return out


def gather_candidates():
    pool = {}
    queries = list(BUCKET_QUERIES.values()) + ARTICLE_QUERIES + [COMMENT_QUERY]
    for q in queries:
        try:
            for c in x_search(q):
                pool[c["id"]] = c  # de-dupe by tweet id
        except Exception as e:  # keep going if one query fails
            print(f"[warn] query failed: {e}")
    return list(pool.values())


def sheets_service():
    creds = Credentials.from_authorized_user_file(os.environ.get("GOOGLE_TOKEN_JSON", "token.json"))
    return build("sheets", "v4", credentials=creds), build("gmail", "v1", credentials=creds)
    # To mint token.json once:
    #   from google_auth_oauthlib.flow import InstalledAppFlow
    #   flow = InstalledAppFlow.from_client_secrets_file("client_secret.json",
    #       ["https://www.googleapis.com/auth/spreadsheets",
    #        "https://www.googleapis.com/auth/gmail.send"])
    #   creds = flow.run_local_server(port=0)
    #   open("token.json","w").write(creds.to_json())


def read_existing_links(sheets, spreadsheet_id, a1_range):
    res = sheets.spreadsheets().values().get(
        spreadsheetId=spreadsheet_id, range=a1_range).execute()
    return {row[0] for row in res.get("values", []) if row}


def select_with_llm(candidates, exclude_links):
    """Ask the LLM to curate. Returns {"reads":[...5], "comments":[...10]}."""
    fresh = [c for c in candidates if c["url"] not in exclude_links]
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    instructions = open(os.path.join(os.path.dirname(__file__), "..", "prompts", "daily_run_prompt.md")).read()
    schema = (
        'Return ONLY JSON: {"reads":[{"bucket","title","handle","summary","url","why"}],'
        '"comments":[{"topic","handle","brief","url","angle"}]}. '
        'Exactly 5 reads (one per bucket: AI Breakthrough, Agentic Systems, '
        'Quantum / Physics, Future Tech, Wildcard) and 10 comments. Prefer real '
        'written articles for reads; prefix summary with "Article — " or "Post — ". '
        'Use only items from the candidate list; never invent.'
    )
    msg = client.messages.create(
        model=ANTHROPIC_MODEL,
        max_tokens=4000,
        messages=[{"role": "user", "content": (
            f"{instructions}\n\n{schema}\n\nCANDIDATES (JSON):\n"
            f"{json.dumps(fresh, ensure_ascii=False)}"
        )}],
    )
    text = msg.content[0].text
    text = text[text.find("{"): text.rfind("}") + 1]  # strip any prose
    return json.loads(text)


def append_rows(sheets, spreadsheet_id, a1_range, rows):
    sheets.spreadsheets().values().append(
        spreadsheetId=spreadsheet_id, range=a1_range,
        valueInputOption="USER_ENTERED", insertDataOption="INSERT_ROWS",
        body={"values": rows}).execute()


def sheet_tab_id(sheets, spreadsheet_id, title):
    meta = sheets.spreadsheets().get(spreadsheetId=spreadsheet_id).execute()
    for s in meta["sheets"]:
        if s["properties"]["title"] == title:
            return s["properties"]["sheetId"]
    raise ValueError(f"tab not found: {title}")


def reassert_dropdown(sheets, spreadsheet_id, tab_title, col_index, values):
    """Re-apply ONE_OF_LIST validation to a Status column (rows 2..2000)."""
    sid = sheet_tab_id(sheets, spreadsheet_id, tab_title)
    req = {"setDataValidation": {
        "range": {"sheetId": sid, "startRowIndex": 1, "endRowIndex": 2000,
                  "startColumnIndex": col_index, "endColumnIndex": col_index + 1},
        "rule": {"condition": {"type": "ONE_OF_LIST",
                               "values": [{"userEnteredValue": v} for v in values]},
                 "showCustomUi": True, "strict": False}}}
    sheets.spreadsheets().batchUpdate(
        spreadsheetId=spreadsheet_id, body={"requests": [req]}).execute()


def build_html(reads, comments):
    def li(items):
        return "".join(items)
    reads_html = li([
        f'<p><b>{r["bucket"]}</b> · {r["handle"]}<br>'
        f'<a href="{r["url"]}">{r["title"]}</a><br>'
        f'<span style="color:#667">{r["summary"]} — {r["why"]}</span></p>'
        for r in reads])
    comments_html = li([
        f'<p><a href="{c["url"]}"><b>{c["handle"]}</b> · {c["topic"]}</a><br>'
        f'<span style="color:#667">{c["angle"]}</span></p>'
        for c in comments])
    return (f"<h2>5 Reads</h2>{reads_html}<h2>10 Posts to Comment On</h2>{comments_html}"
            f'<hr><p><a href="https://docs.google.com/spreadsheets/d/{ARTICLES_SHEET_ID}">Articles sheet</a> · '
            f'<a href="https://docs.google.com/spreadsheets/d/{COMMENTS_SHEET_ID}">Comment Posts sheet</a></p>')


def send_email(gmail, subject, html_body):
    mime = MIMEText(html_body, "html")
    mime["to"] = RECIPIENT
    mime["from"] = RECIPIENT
    mime["subject"] = subject
    raw = base64.urlsafe_b64encode(mime.as_bytes()).decode()
    gmail.users().messages().send(userId="me", body={"raw": raw}).execute()


def main():
    sheets, gmail = sheets_service()

    # 0. dedup
    seen = (read_existing_links(sheets, ARTICLES_SHEET_ID, "Articles!F2:F")
            | read_existing_links(sheets, COMMENTS_SHEET_ID, "Comment Posts!E2:E"))

    # 1. scan  +  2. select
    candidates = gather_candidates()
    picks = select_with_llm(candidates, seen)
    reads, comments = picks["reads"], picks["comments"]

    # 3. write
    append_rows(sheets, ARTICLES_SHEET_ID, "Articles!A1", [
        [TODAY, r["bucket"], r["title"], r["handle"], r["summary"], r["url"], r["why"], ""]
        for r in reads])
    append_rows(sheets, COMMENTS_SHEET_ID, "Comment Posts!A1", [
        [TODAY, c["topic"], c["handle"], c["brief"], c["url"], c["angle"], ""]
        for c in comments])

    # 3b. re-assert the Status dropdowns (appended rows lose validation!)
    reassert_dropdown(sheets, ARTICLES_SHEET_ID, "Articles", 7, ["To Read", "Read", "Skipped"])
    reassert_dropdown(sheets, COMMENTS_SHEET_ID, "Comment Posts", 6, ["To Comment", "Commented", "Skipped"])

    # 4. email
    send_email(gmail, f"{TODAY} - Your X feed", build_html(reads, comments))
    print(f"Done: {len(reads)} reads + {len(comments)} comments written and emailed.")


if __name__ == "__main__":
    main()
