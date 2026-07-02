# Getting your Notion credentials

## 1. Create a Notion integration (this is what gives the agent API access)

1. Go to https://www.notion.so/my-integrations while logged into the
   workspace you want to test with.
2. Click **New integration**. Name it something like "Project Manager Agent".
3. Under Capabilities, make sure **Read content**, **Update content**, and
   **Insert content** are enabled. Leave user info as "no user information"
   unless you specifically need to look up email addresses.
4. Save. Copy the **Internal Integration Secret** — this is your
   `NOTION_API_KEY`. Treat it like a password.

## 2. Share your databases with the integration

An integration can't see anything until you explicitly share pages/databases
with it — this is Notion's main safety boundary, and it's a good one.

1. Open your Projects database in Notion.
2. Click the `•••` menu (top right) → **Connections** → find and add your
   integration.
3. Repeat for your Tasks database.

## 3. Get each database's ID

1. Open the database as a full page in your browser.
2. The URL looks like:
   `https://www.notion.so/yourworkspace/1a2b3c4d5e6f7890abcdef1234567890?v=...`
3. The 32-character string right after your workspace name (before the `?`)
   is the database ID. Copy it into `.env` as `NOTION_PROJECTS_DB_ID` or
   `NOTION_TASKS_DB_ID`.

## 4. Check your actual property names

Open each database and check the exact column names and types (Status,
People, Relation, Date, etc.). `src/notion_actions.py` currently assumes:

| Database | Property     | Type     |
|----------|-------------|----------|
| Projects | Name        | Title    |
| Projects | Description | Text     |
| Projects | Status      | Status   |
| Tasks    | Name        | Title    |
| Tasks    | Status      | Status   |
| Tasks    | Project     | Relation |
| Tasks    | Assignee    | People   |
| Tasks    | Due date    | Date     |

If your names or types differ, edit the property dictionaries in
`src/notion_actions.py` to match — Notion's API will reject a mismatched
property name with a fairly clear error message.

## 5. A note on rate limits

Notion's API allows roughly 3 requests per second per integration. This
scaffold doesn't handle rate-limit backoff yet — fine for testing, but add
retry logic (the `notion-client` library can do this for you) before running
anything with heavy bulk operations.
