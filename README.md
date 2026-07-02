# Notion Project Manager Agent

A Claude-powered agent that creates and manages projects/tasks in Notion, and
reasons about team workload and relationships — built to be your own product,
not a Notion-hosted one.

This is a **starter scaffold**, not a finished product. It's built to teach you
the moving pieces (API keys, tool use, token tracking, model routing) while
giving you real working code to build on.

## How this fits together

```
main.py            <- you run this to chat with the agent
src/agent.py        <- the agent loop: talks to Claude, runs tools, tracks tokens
src/router.py        <- decides Haiku vs Sonnet per turn (see docs/MODEL_STRATEGY.md)
src/tools.py          <- tells Claude what actions it's allowed to take
src/notion_actions.py <- the actual Notion API calls behind those actions
src/prompts.py          <- the agent's persona and ground rules
src/config.py            <- loads your API keys and model names from .env
```

## Setup (first time)

1. **Install dependencies** (do this in a virtual environment — good habit #1):
   ```bash
   cd notion-pm-agent
   python3 -m venv venv
   source venv/bin/activate      # on Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Get your API keys.**
   - Anthropic API key: console.anthropic.com → Settings → API Keys. This is
     separate from your claude.ai login — it's billed by usage (tokens), not
     a subscription.
   - Notion integration token and database IDs: see `docs/NOTION_SETUP.md`.

3. **Set up your `.env` file:**
   ```bash
   cp .env.example .env
   ```
   Then open `.env` and paste in your real keys. **Never commit this file** —
   it's already in `.gitignore`.

4. **Match the Notion property names.** `src/notion_actions.py` assumes your
   Projects/Tasks databases have properties named `Name`, `Status`,
   `Description`, `Project` (relation), `Assignee` (people), and `Due date`.
   If your real databases use different names, edit those strings in
   `notion_actions.py` to match — this is the single most common first bug.

5. **Test against a sandbox workspace first**, not a real client's workspace.
   Create a throwaway Notion workspace with a couple of test databases, point
   your `.env` at that, and confirm the agent behaves the way you expect
   before pointing it at anything real.

6. **Run it:**
   ```bash
   python main.py
   ```

## Good habits baked into this scaffold (and why)

- **Secrets never touch the code.** Keys live in `.env`, loaded via
  `python-dotenv`. This is what lets you hand this project to a client or
  push it to GitHub without leaking credentials.
- **Every API call's token usage is tracked** (`src/agent.py`'s
  `UsageTracker`). You should always be able to see what a session actually
  cost — don't fly blind on usage-based billing.
- **Model routing is explicit and cheap.** Deciding "which model handles
  this" is done with simple keyword heuristics, not another model call —
  calling an LLM to decide which LLM to call defeats the point of saving
  tokens. See `docs/MODEL_STRATEGY.md`.
- **The agent won't silently delete or overwrite data** — that rule lives in
  the system prompt (`src/prompts.py`), and there is intentionally no
  "delete" tool defined in `src/tools.py` at all yet. Add one later only if
  you also add a confirmation step in code, not just in the prompt.
- **`max_tokens` is capped** (1024 in `agent.py`) rather than left huge — an
  easy way to accidentally overspend is an unbounded output limit.

## Sensible next steps once this runs

1. Wire in real Notion database IDs and confirm project/task creation works
   end to end in your sandbox.
2. Watch the `[usage]` print statements for a session or two and sanity-check
   the cost against console.anthropic.com's usage dashboard.
3. Only then start pointing it at anything resembling real client data.
4. Once this pattern works for one client, the `.env`-driven config is what
   makes it replicable — a new client is a new `.env` file and new database
   IDs, not new code.
