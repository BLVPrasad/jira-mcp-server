import os
import requests
from dotenv import load_dotenv

load_dotenv()

JIRA_BASE = os.getenv("JIRA_BASE", "").strip()
EMAIL = os.getenv("JIRA_EMAIL", "").strip()
TOKEN = os.getenv("JIRA_API_TOKEN", "").strip()
PROJECT = os.getenv("JIRA_PROJECT_KEY", "").strip()

auth = (EMAIL, TOKEN)
headers = {"Accept": "application/json"}

print("=== Jira MCP Server - Connection Test ===")
print(f"JIRA_BASE: {JIRA_BASE}")
print(f"EMAIL: {EMAIL}")
print(f"PROJECT: {PROJECT}")
print()

# Test 1: Auth
r = requests.get(f"{JIRA_BASE}/rest/api/3/myself", auth=auth, headers=headers)
print(f"[1] Auth check - Status: {r.status_code}")
if r.status_code == 200:
    data = r.json()
    print(f"    Logged in as: {data.get('displayName')} ({data.get('emailAddress')})")
else:
    print(f"    Error: {r.text[:300]}")

# Test 2: Project access
r2 = requests.get(f"{JIRA_BASE}/rest/api/3/project/{PROJECT}", auth=auth, headers=headers)
print(f"\n[2] Project access - Status: {r2.status_code}")
if r2.status_code == 200:
    proj = r2.json()
    print(f"    Project: {proj.get('name')} (key: {proj.get('key')})")
else:
    print(f"    Error: {r2.text[:300]}")

# Test 3: List issues
r3 = requests.get(
    f"{JIRA_BASE}/rest/api/3/search/jql",
    params={
        "jql": f"project = {PROJECT} AND created >= -90d ORDER BY created DESC",
        "maxResults": 5,
        "fields": "key,summary,status,issuetype"
    },
    auth=auth, headers=headers
)
print(f"\n[3] List issues - Status: {r3.status_code}")
if r3.status_code == 200:
    data = r3.json()
    issues = data.get("issues", [])
    print(f"    Total issues: {len(issues)} (recent only)")
    for issue in issues:
        print(f"    - {issue['key']}: {issue['fields']['summary']}")
else:
    print(f"    Error: {r3.text[:300]}")

print("\n=== Test Complete ===")
