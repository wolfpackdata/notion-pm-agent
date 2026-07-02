"""
Loads API keys and model settings from your .env file.

If you're new to this: environment variables are how you keep secrets (API
keys) out of your actual code. python-dotenv reads the .env file and makes
those values available via os.getenv(). This file is the ONLY place that
should ever read raw keys — everything else imports from here.
"""

import os
from dotenv import load_dotenv

load_dotenv()

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
NOTION_API_KEY = os.getenv("NOTION_API_KEY")
NOTION_PROJECTS_DB_ID = os.getenv("NOTION_PROJECTS_DB_ID")
NOTION_TASKS_DB_ID = os.getenv("NOTION_TASKS_DB_ID")

# Model routing — see docs/MODEL_STRATEGY.md for why these two and not others.
MODEL_FAST = "claude-haiku-4-5-20251001"   # routine, mechanical actions
MODEL_SMART = "claude-sonnet-5"             # workload/relationship reasoning

if not ANTHROPIC_API_KEY:
    raise RuntimeError(
        "Missing ANTHROPIC_API_KEY. Copy .env.example to .env and fill in "
        "your real keys — see README.md."
    )
