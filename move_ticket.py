import requests
import os
from dotenv import load_dotenv

load_dotenv()

base = os.getenv('JIRA_BASE')
email = os.getenv('JIRA_EMAIL')
token = os.getenv('JIRA_API_TOKEN')
issue_key = 'KAN-683'

# Step 1: Get available transitions
url = f'{base}/rest/api/3/issue/{issue_key}/transitions'
auth = (email, token)

r = requests.get(url, auth=auth)
print('Step 1 - Fetching transitions...')
print('Status:', r.status_code)

if r.status_code == 200:
    data = r.json()
    transitions = data.get('transitions', [])

    print(f'Available transitions: {len(transitions)}')
    for t in transitions:
        name = t['name']
        tid = t['id']
        print(f'  - {name} (ID: {tid})')

    # Step 2: Find 'In Progress' transition
    in_progress_id = None
    for t in transitions:
        if t['name'].lower() == 'in progress':
            in_progress_id = t['id']
            break

    if in_progress_id:
        print(f'\nStep 2 - Moving to In Progress (ID: {in_progress_id})...')

        # Step 3: Post transition
        payload = {'transition': {'id': in_progress_id}}
        headers = {'Content-Type': 'application/json'}

        r2 = requests.post(url, json=payload, headers=headers, auth=auth)
        print('Status:', r2.status_code)

        if r2.status_code == 204:
            print('[OK] Ticket moved to In Progress successfully')
        else:
            print('Error:', r2.text)
    else:
        print('❌ In Progress transition not found')
else:
    print('Error:', r.text)
