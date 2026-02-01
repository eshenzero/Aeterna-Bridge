import os
import requests

# This pulls the keys from the GitHub Secrets you set up in Settings
TODOIST_TOKEN = os.getenv("TODOIST_TOKEN")
NOTION_TOKEN = os.getenv("NOTION_TOKEN")
DATABASE_ID = os.getenv("DATABASE_ID")

PILLAR_MAP = {
    "Career": "Career",
    "Wealth": "Wealth",
    "Health": "Health",
    "Self": "Self",
    "Partner": "Partner"
}

def get_todoist_tasks():
    url = "https://api.todoist.com/rest/v2/tasks"
    headers = {"Authorization": f"Bearer {TODOIST_TOKEN}"}
    response = requests.get(url, headers=headers)
    return response.json() if response.status_code == 200 else []

def task_exists_in_notion(task_name, headers):
    url = f"https://api.notion.com/v1/databases/{DATABASE_ID}/query"
    query = {"filter": {"property": "Name", "title": {"equals": task_name}}}
    response = requests.post(url, headers=headers, json=query)
    return len(response.json().get("results", [])) > 0

def push_to_notion(task_name, pillar, headers):
    url = "https://api.notion.com/v1/pages"
    data = {
        "parent": {"database_id": DATABASE_ID},
        "properties": {
            "Name": {"title": [{"text": {"content": task_name}}]},
            "Pillar": {"select": {"name": pillar}},
            "Status": {"status": {"name": "Not started"}}
        }
    }
    res = requests.post(url, headers=headers, json=data)
    return res.status_code == 200

def run_bridge():
    print("🚀 Aeterna Engine: Starting Cloud Sync...")
    notion_headers = {
        "Authorization": f"Bearer {NOTION_TOKEN}",
        "Content-Type": "application/json",
        "Notion-Version": "2022-06-28"
    }

    tasks = get_todoist_tasks()
    for task in tasks:
        name = task['content']
        if task_exists_in_notion(name, notion_headers):
            print(f"⏭️  Skipping: '{name}'")
            continue

        labels = task.get("labels", [])
        pillar = next((PILLAR_MAP[l] for l in labels if l in PILLAR_MAP), "Uncategorized")
        
        if push_to_notion(name, pillar, notion_headers):
            print(f"✅ Teleported: '{name}'")

if __name__ == "__main__":
    run_bridge()
