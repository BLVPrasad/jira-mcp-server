import os, requests
from dotenv import load_dotenv
load_dotenv(override=True)

JIRA_BASE = os.getenv("JIRA_BASE","").strip()
EMAIL = os.getenv("JIRA_EMAIL","").strip()
TOKEN = os.getenv("JIRA_API_TOKEN","").strip()
auth = (EMAIL, TOKEN)
headers = {"Accept": "application/json"}

r = requests.get(
    f"{JIRA_BASE}/rest/api/3/search/jql",
    params={"jql": "project = KAN AND created >= -90d ORDER BY created DESC", "maxResults": 15, "fields": "summary,status,issuetype,parent"},
    auth=auth, headers=headers
)
print("Search status:", r.status_code)
if r.status_code == 200:
    issues = r.json().get("issues", [])
    print(f"Total found: {r.json().get('total')}, showing: {len(issues)}\n")
    for i in issues:
        f = i["fields"]
        itype = f["issuetype"]["name"]
        status = f["status"]["name"]
        summary = f["summary"]
        parent = f.get("parent", {}).get("key", "") if f.get("parent") else ""
        parent_str = f" (parent: {parent})" if parent else ""
        print(f"  {i['key']} [{itype}] {status}{parent_str} - {summary}")
else:
    print(r.text[:300])
