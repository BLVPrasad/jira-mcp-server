import os
import requests
from dotenv import load_dotenv

load_dotenv()

JIRA_BASE = os.getenv("JIRA_BASE", "").strip()
EMAIL = os.getenv("JIRA_EMAIL", "").strip()
TOKEN = os.getenv("JIRA_API_TOKEN", "").strip()

auth = (EMAIL, TOKEN)
headers = {"Accept": "application/json", "Content-Type": "application/json"}

subtasks = ["KAN-463","KAN-464","KAN-465","KAN-466","KAN-467",
            "KAN-468","KAN-469","KAN-470","KAN-471","KAN-472"]

# Get available transitions from first subtask
r = requests.get(f"{JIRA_BASE}/rest/api/3/issue/KAN-463/transitions", auth=auth, headers=headers)
transitions = r.json().get("transitions", [])

print("Available transitions:")
for t in transitions:
    print(f"  ID={t['id']}  Name={t['name']}")

# Find In Progress transition
transition_id = None
for t in transitions:
    if "progress" in t["name"].lower():
        transition_id = t["id"]
        print(f"\nUsing transition: {t['name']} (ID={transition_id})")
        break

if not transition_id:
    print("ERROR: Could not find In Progress transition")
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
        print(f"[OK] {key} -> In Progress")
        success += 1
    else:
        print(f"[FAIL] {key}: {r.status_code} - {r.text[:200]}")

print(f"\nMoved {success}/10 subtasks to In Progress")
