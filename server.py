# import os
# import requests
# from dotenv import load_dotenv
# from fastmcp import FastMCP

# load_dotenv()

# mcp = FastMCP("jira-mcp")

# JIRA_BASE = os.getenv("JIRA_BASE")
# EMAIL = os.getenv("JIRA_EMAIL")
# TOKEN = os.getenv("JIRA_API_TOKEN")
# PROJECT = os.getenv("JIRA_PROJECT_KEY")

# auth = (EMAIL, TOKEN)

# headers = {
#     "Accept": "application/json",
#     "Content-Type": "application/json"
# }

# @mcp.tool()
# def create_issue(summary: str, description: str, issue_type: str = "Task"):
#     """Create a Jira issue"""
#     url = f"{JIRA_BASE}/rest/api/3/issue"

#     payload = {
#         "fields": {
#             "project": {"key": PROJECT},
#             "summary": summary,
#             "description": {
#                 "type": "doc",
#                 "version": 1,
#                 "content": [{
#                     "type": "paragraph",
#                     "content": [{"type": "text", "text": description}]
#                 }]
#             },
#             "issuetype": {"name": issue_type}
#         }
#     }

#     r = requests.post(url, json=payload, auth=auth, headers=headers)

#     if r.status_code != 201:
#         return {"error": r.text}

#     return r.json()


# @mcp.tool()
# def update_issue(issue_key: str, summary: str):
#     """Update Jira issue summary"""
#     url = f"{JIRA_BASE}/rest/api/3/issue/{issue_key}"

#     payload = {"fields": {"summary": summary}}

#     r = requests.put(url, json=payload, auth=auth, headers=headers)

#     if r.status_code not in [200, 204]:
#         return {"error": r.text}

#     return {"status": "updated"}


# @mcp.tool()
# def add_comment(issue_key: str, comment: str):
#     """Add comment to Jira issue"""
#     url = f"{JIRA_BASE}/rest/api/3/issue/{issue_key}/comment"

#     payload = {
#         "body": {
#             "type": "doc",
#             "version": 1,
#             "content": [{
#                 "type": "paragraph",
#                 "content": [{"type": "text", "text": comment}]
#             }]
#         }
#     }

#     r = requests.post(url, json=payload, auth=auth, headers=headers)

#     if r.status_code != 201:
#         return {"error": r.text}

#     return {"status": "comment added"}


# if __name__ == "__main__":
#     mcp.run()




import os
import requests
from dotenv import load_dotenv
from fastmcp import FastMCP

load_dotenv()

mcp = FastMCP("jira-mcp")

JIRA_BASE = os.getenv("JIRA_BASE")
EMAIL = os.getenv("JIRA_EMAIL")
TOKEN = os.getenv("JIRA_API_TOKEN")
PROJECT = os.getenv("JIRA_PROJECT_KEY")

auth = (EMAIL, TOKEN)

headers = {
    "Accept": "application/json",
    "Content-Type": "application/json"
}


# -------------------------------
# CREATE ISSUE
# -------------------------------
@mcp.tool()
def create_issue(summary: str, description: str, issue_type: str = "Task"):
    """Create a Jira issue"""
    url = f"{JIRA_BASE}/rest/api/3/issue"

    payload = {
        "fields": {
            "project": {"key": PROJECT},
            "summary": summary,
            "description": {
                "type": "doc",
                "version": 1,
                "content": [{
                    "type": "paragraph",
                    "content": [{"type": "text", "text": description}]
                }]
            },
            "issuetype": {"name": issue_type}
        }
    }

    r = requests.post(url, json=payload, auth=auth, headers=headers)

    if r.status_code != 201:
        return {"error": r.text}

    return r.json()


# -------------------------------
# UPDATE ISSUE
# -------------------------------
@mcp.tool()
def update_issue(issue_key: str, summary: str):
    """Update Jira issue summary"""
    url = f"{JIRA_BASE}/rest/api/3/issue/{issue_key}"

    payload = {"fields": {"summary": summary}}

    r = requests.put(url, json=payload, auth=auth, headers=headers)

    if r.status_code not in [200, 204]:
        return {"error": r.text}

    return {"status": "updated"}


# -------------------------------
# ADD COMMENT
# -------------------------------
@mcp.tool()
def add_comment(issue_key: str, comment: str):
    """Add comment to Jira issue"""
    url = f"{JIRA_BASE}/rest/api/3/issue/{issue_key}/comment"

    payload = {
        "body": {
            "type": "doc",
            "version": 1,
            "content": [{
                "type": "paragraph",
                "content": [{"type": "text", "text": comment}]
            }]
        }
    }

    r = requests.post(url, json=payload, auth=auth, headers=headers)

    if r.status_code != 201:
        return {"error": r.text}

    return {"status": "comment added"}


# -------------------------------
# MOVE / TRANSITION ISSUE
# -------------------------------
def transition_issue(issue_key, status_name):
    """Internal function to move issue"""

    url = f"{JIRA_BASE}/rest/api/3/issue/{issue_key}/transitions"

    # Get available transitions
    r = requests.get(url, auth=auth, headers=headers)

    if r.status_code != 200:
        return {"error": r.text}

    transitions = r.json().get("transitions", [])

    transition_id = None

    for t in transitions:
        if t["name"].lower() == status_name.lower():
            transition_id = t["id"]
            break

    if not transition_id:
        return {"error": f"Status '{status_name}' not found. Available: {[t['name'] for t in transitions]}"}

    payload = {
        "transition": {
            "id": transition_id
        }
    }

    r = requests.post(url, json=payload, auth=auth, headers=headers)

    if r.status_code == 204:
        return {"status": f"{issue_key} moved to {status_name}"}
    else:
        return {"error": r.text}


@mcp.tool()
def move_issue(issue_key: str, status: str):
    """Move a Jira issue to a new status (To Do, In Progress, Done)"""
    return transition_issue(issue_key, status)


# -------------------------------
# RUN SERVER
# -------------------------------
if __name__ == "__main__":
    mcp.run()