import os
import requests
from dotenv import load_dotenv

load_dotenv()

JIRA_BASE = os.getenv("JIRA_BASE", "").strip()
EMAIL = os.getenv("JIRA_EMAIL", "").strip()
TOKEN = os.getenv("JIRA_API_TOKEN", "").strip()

auth = (EMAIL, TOKEN)
headers = {"Accept": "application/json", "Content-Type": "application/json"}

TARGET = "In Progress"   # status to move all issues to

subtasks = ["KAN-1","KAN-2","KAN-3","KAN-4","KAN-5",
            "KAN-6","KAN-7","KAN-8","KAN-9"]

# Get available transitions from first subtask
r = requests.get(f"{JIRA_BASE}/rest/api/3/issue/{subtasks[0]}/transitions", auth=auth, headers=headers)
transitions = r.json().get("transitions", [])

print("Available transitions:")
for t in transitions:
    print(f"  ID={t['id']}  Name={t['name']}")

# Find the TARGET transition
transition_id = None
for t in transitions:
    if t["name"].lower() == TARGET.lower():
        transition_id = t["id"]
        print(f"\nUsing transition: {t['name']} (ID={transition_id})")
        break

if not transition_id:
    print(f"ERROR: Could not find {TARGET} transition")
    exit(1)

print()
success = 0
for key in subtasks:
    payload = {"transition": {"id": transition_id}}
    r = requests.post(
        f"{JIRA_BASE}/rest/api/3/issue/{key}/transitions",
        json=payload, auth=auth, headers=headers
    )
    if r.status_code == 204:
        print(f"[OK] {key} -> {TARGET}")
        success += 1
    else:
        print(f"[FAIL] {key}: {r.status_code} - {r.text[:200]}")

print(f"\nMoved {success}/{len(subtasks)} issues to {TARGET}")
