#!/usr/bin/env python3
"""Klient JiraMock (/api/v1) dla OpenClaw: poll / comment / ack / seed."""
import os, sys, json, pathlib, urllib.request, urllib.error

BASE = os.environ["JIRA_BASE_URL"].rstrip("/")
TOKEN = os.environ["JIRA_TOKEN"]
CRITICAL = {p.strip() for p in os.environ.get("JIRA_CRITICAL_PRIORITIES", "Highest").split(",") if p.strip()}
DONE = {s.strip().lower() for s in os.environ.get("JIRA_DONE_STATUSES", "Done").split(",") if s.strip()}
PROJECT = os.environ.get("JIRA_PROJECT", "").strip()
COMMENT_PATH = os.environ.get("JIRA_COMMENT_PATH", "/api/v1/issues/{key}/comments")
COMMENT_FIELD = os.environ.get("JIRA_COMMENT_FIELD", "body")
STATE = pathlib.Path.home() / ".openclaw" / "jira-seen.json"

def call(method, path, body=None):
    h = {"Accept": "application/json", "Authorization": f"Bearer {TOKEN}"}
    data = None
    if body is not None:
        h["Content-Type"] = "application/json"
        data = json.dumps(body).encode()
    req = urllib.request.Request(BASE + path, data=data, headers=h, method=method)
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            txt = r.read().decode()
            return json.loads(txt) if txt.strip() else {}
    except urllib.error.HTTPError as e:
        sys.exit(f"HTTP {e.code} {method} {path}: {e.read().decode()[:300]}")
    except urllib.error.URLError as e:
        sys.exit(f"Brak połączenia z {BASE}: {e.reason}")

def seen():
    return set(json.loads(STATE.read_text())) if STATE.exists() else set()

def save(s):
    STATE.write_text(json.dumps(sorted(s)))

def all_issues():
    data = call("GET", "/api/v1/issues")
    if isinstance(data, dict):
        data = data.get("items") or data.get("issues") or []
    return data

def critical_issues():
    return [i for i in all_issues()
            if i.get("priority") in CRITICAL
            and str(i.get("status", "")).lower() not in DONE
            and (not PROJECT or i.get("projectKey") == PROJECT)]

def poll():
    s = seen()
    fields = ("key", "projectKey", "title", "type", "priority", "status",
              "category", "reporter", "assignee", "createdAt")
    out = []
    for i in critical_issues():
        if i["key"] in s:
            continue
        item = {k: i.get(k) for k in fields}
        item["description"] = (i.get("description") or "")[:2000]
        out.append(item)
    print(json.dumps(out, ensure_ascii=False, indent=2) if out else "NO_NEW_ISSUES")

def comment(key, text):
    issue_id = ""
    if "{id}" in COMMENT_PATH:
        match = [i for i in all_issues() if i.get("key") == key]
        if not match:
            sys.exit(f"Nie znaleziono zadania {key}")
        issue_id = match[0]["id"]
    call("POST", COMMENT_PATH.format(key=key, id=issue_id), {COMMENT_FIELD: text})
    print("OK")

def ack(key):
    s = seen(); s.add(key); save(s); print("OK")

def seed():
    s = seen() | {i["key"] for i in critical_issues()}
    save(s); print(f"Oznaczono jako widziane: {len(s)}")

if __name__ == "__main__":
    cmd, *args = sys.argv[1:] or ["poll"]
    {"poll": poll, "comment": comment, "ack": ack, "seed": seed}[cmd](*args)
