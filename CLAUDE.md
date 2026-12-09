# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Setup

```bash
python -m venv venv
venv\Scripts\activate          # Windows PowerShell
# source venv/bin/activate     # Linux/macOS
pip install -r requirements.txt
```

Required `.env` file in project root:
```
JIRA_BASE=https://your-domain.atlassian.net
JIRA_EMAIL=your-email@example.com
JIRA_API_TOKEN=your-api-token
JIRA_PROJECT_KEY=PROJ
```

## Running

```bash
python server.py               # Start MCP server
python test_jira.py            # Verify Jira auth and connectivity
python check_issues.py         # List 15 most recent issues via JQL
python report.py               # Print parent + subtask status report
python token_audit.py          # Analyze project token footprint vs Claude context window
```

## Architecture

This is a **FastMCP server** — `server.py` is the only runtime entry point. It exposes 4 tools to Claude via the MCP protocol:

| Tool | Jira API | Success Code |
|---|---|---|
| `create_issue(summary, description, issue_type="Task")` | `POST /rest/api/3/issue` | 201 |
| `update_issue(issue_key, summary)` | `PUT /rest/api/3/issue/{key}` | 200 or 204 |
| `add_comment(issue_key, comment)` | `POST /rest/api/3/issue/{key}/comment` | 201 |
| `move_issue(issue_key, status)` | `GET` then `POST /rest/api/3/issue/{key}/transitions` | 204 |

All tools use HTTP Basic Auth `(EMAIL, TOKEN)` and Jira REST API v3.

**Key pattern — Jira ADF format**: Descriptions and comments must be wrapped in Atlassian Document Format, not plain strings:
```python
{
    "type": "doc",
    "version": 1,
    "content": [{"type": "paragraph", "content": [{"type": "text", "text": "..."}]}]
}
```

**`move_issue` is two-step**: It first GETs available transitions for the issue, matches by name (case-insensitive), then POSTs the transition ID. If the status name doesn't exist in the workflow it returns the list of available names in the error.

**Error convention**: All tools return `{"error": message}` on failure and a success dict on success — never raise exceptions.

## VS Code / Claude Integration

[.vscode/mcp.json](.vscode/mcp.json) registers this server with VS Code so Claude discovers the tools automatically:
```json
{
  "servers": {
    "jira": {
      "command": "python",
      "args": ["server.py"]
    }
  }
}
```

The virtual environment must be activated before VS Code launches the server, or `python` must resolve to the venv interpreter.

## Utility Scripts

These are standalone scripts (not part of the MCP server) that share the same `.env` credentials:

- [check_issues.py](check_issues.py) — JQL search, shows key/type/status/parent for 15 issues
- [move_subtasks.py](move_subtasks.py) — Hardcoded batch transition for subtasks KAN-463 to KAN-472
- [report.py](report.py) — Fetches parent ticket + subtasks, prints ASCII status table
- [token_audit.py](token_audit.py) — Counts tokens per file using tiktoken, compares against model context windows (Claude 200K, GPT-4o 128K, Gemini 1M), outputs to `token_audit_report.json`

## Jira API Notes

- Issue types: `Task`, `Bug`, `Story`, `Sub-task`, `Epic`
- Valid transition names depend on the project's workflow configuration — query transitions first when unsure
- `JIRA_PROJECT_KEY` scopes `create_issue` to one project; all other tools operate by issue key and are project-agnostic
- Jira Cloud API token obtained from https://id.atlassian.com/manage/api-tokens (single-view on creation)
