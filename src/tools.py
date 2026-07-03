"""
Defines what Claude is allowed to do, and wires each tool name to the real
Python function that runs it. This is the "function calling" layer: Claude
never touches Notion directly — it asks to run one of these named tools with
some arguments, your code runs it, and you hand the result back.

Notice there's no "delete" tool. Add one later only alongside an explicit
confirmation step in agent.py — never let a delete action run unattended.
"""

from src.notion_actions import (
    create_project,
    create_task,
    list_team_members,
    get_database_schema,
    query_tasks,
)

TOOLS = [
    {
        "name": "create_project",
        "description": "Create a new project in the Notion Projects database.",
        "input_schema": {
            "type": "object",
            "properties": {
                "name": {"type": "string", "description": "Project name"},
                "description": {"type": "string", "description": "Short project description"},
                "status": {"type": "string", "description": "Initial status, e.g. 'Not started'"},
            },
            "required": ["name"],
        },
    },
    {
        "name": "create_task",
        "description": "Create a new task, optionally linked to a project and an assignee.",
        "input_schema": {
            "type": "object",
            "properties": {
                "title": {"type": "string"},
                "project_id": {"type": "string", "description": "Notion page ID of the parent project"},
                "assignee_id": {"type": "string", "description": "Notion user ID of the assignee"},
                "due_date": {
                    "type": "string",
                    "description": "ISO date, e.g. 2026-07-15. Defaults to two weeks from today if omitted — do not guess one yourself.",
                },
                "status": {"type": "string"},
                "priority": {
                    "type": "string",
                    "description": "Optional priority, e.g. 'High'/'Medium'/'Low'. Leave unset unless the user specifies one — do not default to 'Medium'.",
                },
            },
            "required": ["title"],
        },
    },
    {
        "name": "list_team_members",
        "description": "List the people in this workspace, to match names to Notion user IDs.",
        "input_schema": {"type": "object", "properties": {}},
    },
    {
        "name": "get_database_schema",
        "description": "Inspect a database's properties and relations, to understand how projects, tasks, and people connect before acting.",
        "input_schema": {
            "type": "object",
            "properties": {"database_id": {"type": "string"}},
            "required": ["database_id"],
        },
    },
    {
        "name": "query_tasks",
        "description": "Query the Tasks database (optionally filtered) to see existing work, e.g. for spotting workload imbalance.",
        "input_schema": {
            "type": "object",
            "properties": {
                "filter_obj": {"type": "object", "description": "Optional Notion API filter object"}
            },
        },
    },
]

DISPATCH = {
    "create_project": lambda **kwargs: create_project(**kwargs),
    "create_task": lambda **kwargs: create_task(**kwargs),
    "list_team_members": lambda **kwargs: list_team_members(),
    "get_database_schema": lambda **kwargs: get_database_schema(**kwargs),
    "query_tasks": lambda **kwargs: query_tasks(**kwargs),
}
