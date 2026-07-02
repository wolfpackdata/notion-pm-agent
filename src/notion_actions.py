"""
The actual Notion API calls. Everything here is a plain Python function —
src/tools.py is what exposes these to Claude as callable "tools."

IMPORTANT: the property names below (Name, Status, Project, Assignee, Due
date) must match your real Notion database schema exactly, including
capitalization. See docs/NOTION_SETUP.md.
"""

from notion_client import Client
from src.config import NOTION_API_KEY, NOTION_PROJECTS_DB_ID, NOTION_TASKS_DB_ID

notion = Client(auth=NOTION_API_KEY)


def create_project(name: str, description: str = "", status: str = "Not started") -> dict:
    """Create a new project page in the Projects database."""
    page = notion.pages.create(
        parent={"database_id": NOTION_PROJECTS_DB_ID},
        properties={
            "Name": {"title": [{"text": {"content": name}}]},
            "Description": {"rich_text": [{"text": {"content": description}}]},
            "Status": {"status": {"name": status}},
        },
    )
    return {"id": page["id"], "url": page["url"]}


def create_task(
    title: str,
    project_id: str = None,
    assignee_id: str = None,
    due_date: str = None,
    status: str = "Not started",
) -> dict:
    """Create a new task, optionally linked to a project and/or assignee."""
    properties = {
        "Name": {"title": [{"text": {"content": title}}]},
        "Status": {"status": {"name": status}},
    }
    if project_id:
        properties["Project"] = {"relation": [{"id": project_id}]}
    if assignee_id:
        properties["Assignee"] = {"people": [{"id": assignee_id}]}
    if due_date:
        properties["Due date"] = {"date": {"start": due_date}}

    page = notion.pages.create(parent={"database_id": NOTION_TASKS_DB_ID}, properties=properties)
    return {"id": page["id"], "url": page["url"]}


def list_team_members() -> list:
    """List the people in this workspace, so the agent can match names to IDs."""
    users = notion.users.list()
    return [
        {"id": u["id"], "name": u.get("name")}
        for u in users["results"]
        if u.get("type") == "person"
    ]


def get_database_schema(database_id: str) -> dict:
    """Inspect a database's properties — useful for understanding relations
    between projects, tasks, and people before creating anything."""
    db = notion.databases.retrieve(database_id=database_id)
    return {name: prop["type"] for name, prop in db["properties"].items()}


def query_tasks(filter_obj: dict = None) -> list:
    """Query the Tasks database, optionally with a Notion API filter object,
    e.g. to see everything assigned to one person or due this week."""
    kwargs = {"database_id": NOTION_TASKS_DB_ID}
    if filter_obj:
        kwargs["filter"] = filter_obj
    results = notion.databases.query(**kwargs)
    return results["results"]
