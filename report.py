import os
import requests
from dotenv import load_dotenv

load_dotenv()

JIRA_BASE = os.getenv("JIRA_BASE", "").strip()
EMAIL = os.getenv("JIRA_EMAIL", "").strip()
TOKEN = os.getenv("JIRA_API_TOKEN", "").strip()
PROJECT = os.getenv("JIRA_PROJECT_KEY", "").strip()

auth = (EMAIL, TOKEN)
headers = {"Accept": "application/json", "Content-Type": "application/json"}

# Fetch parent ticket KAN-462 with subtasks
r = requests.get(
    f"{JIRA_BASE}/rest/api/3/issue/KAN-462",
    params={"fields": "summary,status,issuetype,subtasks,created,assignee,priority"},
    auth=auth, headers=headers
)

issue = r.json()
fields = issue["fields"]

print("=" * 60)
print("JIRA TICKET REPORT")
print("=" * 60)
print(f"Parent Ticket : KAN-462")
print(f"Summary       : {fields['summary']}")
print(f"Type          : {fields['issuetype']['name']}")
print(f"Status        : {fields['status']['name']}")
print(f"Created       : {fields['created'][:10]}")
assignee = fields.get("assignee")
print(f"Assignee      : {assignee['displayName'] if assignee else 'Unassigned'}")
print()

subtasks = fields.get("subtasks", [])
print(f"Sub-tasks ({len(subtasks)} total):")
print("-" * 60)

status_counts = {}
for i, sub in enumerate(subtasks, 1):
    sub_r = requests.get(
        f"{JIRA_BASE}/rest/api/3/issue/{sub['key']}",
        params={"fields": "summary,status,assignee,priority"},
        auth=auth, headers=headers
    )
    sf = sub_r.json()["fields"]
    status = sf["status"]["name"]
    summary = sf["summary"]
    assignee = sf.get("assignee")
    assignee_name = assignee["displayName"] if assignee else "Unassigned"

    status_counts[status] = status_counts.get(status, 0) + 1
    print(f"  {i:>2}. {sub['key']}  [{status:<12}]  {summary}")
    print(f"       Assignee: {assignee_name}")

print()
print("=" * 60)
print("SUMMARY")
print("=" * 60)
print(f"  Total Sub-tasks : {len(subtasks)}")
for status, count in status_counts.items():
    print(f"  {status:<15} : {count}")
print("=" * 60)
