# Architecture & Workflow Diagrams — Jira MCP Server

---

## 1. System Architecture Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                        DEVELOPER / USER                         │
└──────────────────────────────┬──────────────────────────────────┘
                               │  Natural Language
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│                    VS CODE + CLAUDE EXTENSION                    │
│                                                                  │
│   "Create a bug ticket for login failure"                        │
│   "Move KAN-463 to In Progress"                                  │
└──────────────────────────────┬──────────────────────────────────┘
                               │  MCP Protocol (stdio)
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│                        server.py (FastMCP)                       │
│                                                                  │
│   ┌─────────────┐  ┌──────────────┐  ┌────────────┐            │
│   │create_issue │  │ update_issue │  │ add_comment│            │
│   └─────────────┘  └──────────────┘  └────────────┘            │
│              ┌─────────────────────┐                            │
│              │     move_issue      │                            │
│              └─────────────────────┘                            │
│                                                                  │
│   Config: load_dotenv() → JIRA_BASE, EMAIL, TOKEN, PROJECT      │
│   Auth:   (EMAIL, TOKEN) HTTP Basic Auth                         │
└──────────────────────────────┬──────────────────────────────────┘
                               │  HTTPS / REST API v3
                               ▼
┌─────────────────────────────────────────────────────────────────┐
│               ATLASSIAN JIRA CLOUD                               │
│           https://<domain>.atlassian.net                         │
│                                                                  │
│   /rest/api/3/issue              (create / update)              │
│   /rest/api/3/issue/{key}/comment                               │
│   /rest/api/3/issue/{key}/transitions                           │
│   /rest/api/3/search / search/jql                               │
│   /rest/api/3/myself                                            │
│   /rest/api/3/project/{key}                                     │
└─────────────────────────────────────────────────────────────────┘
```

---

## 2. Server Startup & MCP Registration Flow

```
python server.py
       │
       ▼
load_dotenv()
       │
       ├── JIRA_BASE  ──┐
       ├── JIRA_EMAIL   ├──► auth = (EMAIL, TOKEN)
       ├── JIRA_API_TOKEN│   headers = {Accept, Content-Type}
       └── JIRA_PROJECT_KEY
       │
       ▼
mcp = FastMCP("jira-mcp")
       │
       ├── @mcp.tool()  create_issue()
       ├── @mcp.tool()  update_issue()
       ├── @mcp.tool()  add_comment()
       └── @mcp.tool()  move_issue()
       │
       ▼
mcp.run()
       │
       ▼
   Listening on stdio
       │
       ▼
VS Code reads .vscode/mcp.json
       │
       └──► Claude discovers 4 tools → available in chat
```

---

## 3. Tool: create_issue

```
Claude calls: create_issue(summary, description, issue_type="Task")
       │
       ▼
Build ADF payload:
{
  "fields": {
    "project": {"key": PROJECT},
    "summary": summary,
    "description": {
      "type": "doc", "version": 1,
      "content": [{"type": "paragraph",
                   "content": [{"type": "text", "text": description}]}]
    },
    "issuetype": {"name": issue_type}
  }
}
       │
       ▼
POST /rest/api/3/issue
       │
       ├── status == 201 ──► return r.json()  ✅
       │                      (contains key, id, self, etc.)
       │
       └── status != 201 ──► return {"error": r.text}  ❌
```

---

## 4. Tool: update_issue

```
Claude calls: update_issue(issue_key, summary)
       │
       ▼
Build payload:
{"fields": {"summary": summary}}
       │
       ▼
PUT /rest/api/3/issue/{issue_key}
       │
       ├── status in [200, 204] ──► return {"status": "updated"}  ✅
       │
       └── status not in [200, 204] ──► return {"error": r.text}  ❌
```

---

## 5. Tool: add_comment

```
Claude calls: add_comment(issue_key, comment)
       │
       ▼
Build ADF payload:
{
  "body": {
    "type": "doc", "version": 1,
    "content": [{"type": "paragraph",
                 "content": [{"type": "text", "text": comment}]}]
  }
}
       │
       ▼
POST /rest/api/3/issue/{issue_key}/comment
       │
       ├── status == 201 ──► return {"status": "comment added"}  ✅
       │
       └── status != 201 ──► return {"error": r.text}  ❌
```

---

## 6. Tool: move_issue (Two-Phase Transition)

```
Claude calls: move_issue(issue_key, status)
       │
       ▼
── PHASE 1: DISCOVER ──────────────────────────────────────────
       │
       ▼
GET /rest/api/3/issue/{issue_key}/transitions
       │
       ├── status != 200 ──► return {"error": r.text}  ❌
       │
       └── status == 200
               │
               ▼
       transitions = [{"id": "11", "name": "To Do"},
                      {"id": "21", "name": "In Progress"},
                      {"id": "31", "name": "Done"}, ...]
               │
               ▼
── PHASE 2: MATCH ─────────────────────────────────────────────
               │
               ▼
       for t in transitions:
           if t["name"].lower() == status.lower()
               │
               ├── match found ──► transition_id = t["id"]
               │
               └── no match ──► return {
                                  "error": "Status 'X' not found.
                                   Available: [To Do, In Progress, Done]"
                                }  ❌
               │
               ▼
── PHASE 3: APPLY ─────────────────────────────────────────────
               │
               ▼
       POST /rest/api/3/issue/{issue_key}/transitions
       payload: {"transition": {"id": transition_id}}
               │
               ├── status == 204 ──► return {"status": "KAN-X moved to Y"}  ✅
               │
               └── status != 204 ──► return {"error": r.text}  ❌
```

---

## 7. Utility Script: test_jira.py (Connection Diagnostic)

```
python test_jira.py
       │
       ▼
load_dotenv() → JIRA_BASE, EMAIL, TOKEN, PROJECT
       │
       ▼
── TEST 1: AUTH ───────────────────────────────────────────────
GET /rest/api/3/myself
       ├── 200 → print displayName, emailAddress  ✅
       └── !200 → print error text  ❌
       │
       ▼
── TEST 2: PROJECT ACCESS ─────────────────────────────────────
GET /rest/api/3/project/{PROJECT}
       ├── 200 → print project name + key  ✅
       └── !200 → print error text  ❌
       │
       ▼
── TEST 3: LIST ISSUES ────────────────────────────────────────
GET /rest/api/3/search
params: jql="project=PROJECT ORDER BY created DESC", maxResults=3
       ├── 200 → print total count + 3 issue keys/summaries  ✅
       └── !200 → print error text  ❌
       │
       ▼
"=== Test Complete ==="
```

---

## 8. Utility Script: check_issues.py (Recent Issue Lister)

```
python check_issues.py
       │
       ▼
load_dotenv() → JIRA_BASE, EMAIL, TOKEN
       │
       ▼
GET /rest/api/3/search/jql
params:
  jql       = "project=KAN ORDER BY created DESC"
  maxResults = 15
  fields    = "summary, status, issuetype, parent"
       │
       ├── status == 200
       │       │
       │       ▼
       │   for each issue:
       │       extract: key, issuetype, status, summary, parent.key
       │       print: "KAN-XXX [Type] Status (parent: KAN-YYY) - Summary"
       │
       └── status != 200 → print r.text[:300]
```

---

## 9. Utility Script: move_subtasks.py (Batch Transition)

```
python move_subtasks.py
       │
       ▼
load_dotenv() → JIRA_BASE, EMAIL, TOKEN
       │
       ▼
subtasks = [KAN-463 ... KAN-472]  (10 hardcoded keys)
       │
       ▼
── STEP 1: DISCOVER TRANSITIONS ───────────────────────────────
GET /rest/api/3/issue/KAN-463/transitions
       │
       ▼
Print all available transitions (ID + Name)
       │
       ▼
for t in transitions:
    if "progress" in t["name"].lower()
        │
        ├── found  → transition_id = t["id"]
        │
        └── not found → print ERROR, exit(1)
       │
       ▼
── STEP 2: BATCH APPLY ────────────────────────────────────────
for key in [KAN-463 ... KAN-472]:
       │
       ▼
    POST /rest/api/3/issue/{key}/transitions
    payload: {"transition": {"id": transition_id}}
       │
       ├── 204 → print "[OK] {key} -> In Progress"   success += 1
       └── !204 → print "[FAIL] {key}: {status} - {text}"
       │
       ▼
print "Moved {success}/10 subtasks to In Progress"
```

---

## 10. Utility Script: report.py (Ticket Status Report)

```
python report.py
       │
       ▼
load_dotenv() → JIRA_BASE, EMAIL, TOKEN, PROJECT
       │
       ▼
── FETCH PARENT ───────────────────────────────────────────────
GET /rest/api/3/issue/KAN-462
fields: summary, status, issuetype, subtasks, created, assignee, priority
       │
       ▼
Print parent ticket header:
  Parent Ticket, Summary, Type, Status, Created, Assignee
       │
       ▼
subtasks = fields["subtasks"]   (list of subtask stubs)
       │
       ▼
── FETCH EACH SUBTASK ─────────────────────────────────────────
for each subtask in subtasks:
       │
       ▼
    GET /rest/api/3/issue/{subtask.key}
    fields: summary, status, assignee, priority
       │
       ▼
    Print: index, key, [status], summary
           Assignee: displayName or "Unassigned"
           status_counts[status] += 1
       │
       ▼
── SUMMARY TABLE ──────────────────────────────────────────────
Print:
  Total Sub-tasks: N
  For each status → count
  (e.g. In Progress: 7, To Do: 2, Done: 1)
```

---

## 11. Utility Script: token_audit.py (Token Consumption Analyzer)

```
python token_audit.py [--model claude|gpt4o|gemini|deepseek]
                      [--top N]
                      [--context CUSTOM_INT]
       │
       ▼
── SETUP ──────────────────────────────────────────────────────
Parse args → model_context (default: claude = 200,000)
enc = tiktoken.get_encoding("cl100k_base")
       │
       ▼
── FILE SCAN ──────────────────────────────────────────────────
Path(".").rglob("*")
       │
       ▼
Filter: skip dirs in IGNORE_DIRS
  (.git, venv, __pycache__, node_modules, dist, build, ...)
       │
       ▼
For each file:
       │
       ├── read_file_content(file_path)  [utf-8, errors=ignore]
       │
       ├── skip if empty
       │
       ├── tokens = len(enc.encode(content))
       │
       ├── category = categorize_file(file_path)
       │       │
       │       └── match against CATEGORY_RULES patterns:
       │             cursor_rules, copilot_rules, markdown_docs,
       │             prompts, python, javascript_typescript, java,
       │             go, rust, c_cpp, configs, xml_html, sql,
       │             shell, hooks, mcp, notebooks, logs, other
       │
       ├── category_totals[category] += tokens
       └── file_data.append({path, tokens, category})
       │
       ▼
── ANALYSIS ───────────────────────────────────────────────────
total_tokens   = sum(category_totals.values())
remaining      = model_context - total_tokens
usage_percent  = (total_tokens / model_context) * 100
       │
       ▼
── RECOMMENDATIONS ────────────────────────────────────────────
For each model in MODEL_CONTEXT_WINDOWS:
    if model_context >= total_tokens → show remaining
    else → show "short by N tokens"

Best fit = smallest model that still fits → print recommendation
       │
       ▼
── OUTPUT TABLES ──────────────────────────────────────────────
┌─────────────────────────────────────────┐
│  AI Context Token Breakdown             │
│  Category │ Tokens │ % Usage            │
│  python   │  5,354 │  2.68%             │
│  markdown │  2,760 │  1.38%             │
│  configs  │    531 │  0.27%             │
│  ...                                    │
└─────────────────────────────────────────┘

┌─────────────────────────────────────────┐
│  Context Window Summary                  │
│  Total Tokens    │  8,655               │
│  Model Context   │ 200,000              │
│  Remaining       │ 191,345              │
│  Usage %         │  4.33%               │
└─────────────────────────────────────────┘

Warnings:
  > 80% usage → RED WARNING
  > 60% usage → YELLOW NOTICE
       │
       ▼
┌─────────────────────────────────────────┐
│  Top N Largest Token Consumers           │
│  Tokens │ Category │ File               │
│   2,363 │ python   │ token_audit.py     │
│   1,491 │ python   │ server.py          │
│   ...                                   │
└─────────────────────────────────────────┘
       │
       ▼
── EXPORT ─────────────────────────────────────────────────────
Write token_audit_report.json:
{
  "total_tokens": N,
  "model_context": N,
  "remaining_context": N,
  "usage_percent": N,
  "categories": {...},
  "largest_files": [...]
}
```

---

## 12. VS Code MCP Integration Flow

```
VS Code starts
       │
       ▼
Reads .vscode/mcp.json:
{
  "servers": {
    "jira": {
      "command": "python",
      "args": ["server.py"]
    }
  }
}
       │
       ▼
Spawns child process: python server.py
       │
       ▼
server.py starts → registers 4 tools via FastMCP
       │
       ▼
MCP tool discovery handshake (JSON-RPC over stdio)
       │
       ▼
Claude extension receives tool list:
  - create_issue
  - update_issue
  - add_comment
  - move_issue
       │
       ▼
User types prompt in Claude chat
       │
       ▼
Claude selects appropriate tool + fills params
       │
       ▼
JSON-RPC call → server.py tool function
       │
       ▼
HTTP request to Jira REST API
       │
       ▼
Response JSON returned to Claude
       │
       ▼
Claude formats and displays result to user
```

---

## 13. Jira ADF Document Format (Shared Pattern)

Both `create_issue` (description field) and `add_comment` (body field) use the Atlassian Document Format:

```
Plain text string
       │
       ▼ wrap in ADF
{
  "type": "doc",
  "version": 1,
  "content": [
    {
      "type": "paragraph",
      "content": [
        {
          "type": "text",
          "text": "<original string>"
        }
      ]
    }
  ]
}
       │
       ▼
Sent as JSON body in POST request
Jira renders as formatted paragraph in UI
```

---

## 14. Error Handling Strategy (All Tools)

```
HTTP request
       │
       ├── Network error / timeout
       │       └── requests raises exception (uncaught — propagates to MCP)
       │
       ├── HTTP 4xx / 5xx
       │       └── return {"error": r.text}
       │               │
       │               └── Claude receives error dict → informs user
       │
       └── HTTP success (201 / 200 / 204)
               └── return success dict or r.json()
                       │
                       └── Claude receives result → reports to user
```

---

## 15. Credential & Configuration Flow

```
.env file (project root)
  JIRA_BASE=https://...atlassian.net
  JIRA_EMAIL=user@example.com
  JIRA_API_TOKEN=ATATT3x...
  JIRA_PROJECT_KEY=KAN
       │
       ▼
python-dotenv: load_dotenv()
       │
       ▼
os.getenv("JIRA_BASE")   → JIRA_BASE
os.getenv("JIRA_EMAIL")  → EMAIL
os.getenv("JIRA_API_TOKEN") → TOKEN
os.getenv("JIRA_PROJECT_KEY") → PROJECT
       │
       ▼
auth    = (EMAIL, TOKEN)          → passed as requests auth=
headers = {Accept, Content-Type}  → passed as requests headers=
PROJECT → used in create_issue payload only
JIRA_BASE → prefixes every API URL
```
