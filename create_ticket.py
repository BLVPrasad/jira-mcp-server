import os
import requests
from dotenv import load_dotenv

load_dotenv()

JIRA_BASE = os.getenv('JIRA_BASE')
EMAIL = os.getenv('JIRA_EMAIL')
TOKEN = os.getenv('JIRA_API_TOKEN')
PROJECT = os.getenv('JIRA_PROJECT_KEY')

auth = (EMAIL, TOKEN)
headers = {
    'Accept': 'application/json',
    'Content-Type': 'application/json'
}

# Create issue
url = f'{JIRA_BASE}/rest/api/3/issue'
payload = {
    'fields': {
        'project': {'key': PROJECT},
        'summary': 'Kiran 25 Sep Product',
        'description': {
            'type': 'doc',
            'version': 1,
            'content': [{
                'type': 'paragraph',
                'content': [{'type': 'text', 'text': 'Created via MCP test'}]
            }]
        },
        'issuetype': {'name': 'Task'}
    }
}

r = requests.post(url, json=payload, auth=auth, headers=headers)

print('=== Ticket Creation Result ===')
print(f'Status Code: {r.status_code}')
if r.status_code == 201:
    data = r.json()
    key = data.get('key')
    id_val = data.get('id')
    print(f'✅ Ticket Created Successfully!')
    print(f'Issue Key: {key}')
    print(f'Issue ID: {id_val}')
    print(f'URL: {JIRA_BASE}/browse/{key}')
else:
    print(f'❌ Error: {r.text}')
