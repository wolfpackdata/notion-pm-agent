"""
The agent loop. If you're new to tool use / function calling, here's the
shape of what happens on every turn:

1. You send Claude the conversation + the list of tools it's allowed to use.
2. Claude replies either with a normal text answer, OR a request to run one
   or more tools (stop_reason == "tool_use").
3. If it's a tool request, YOUR code runs the real function and sends the
   result back as a "tool_result" message.
4. Claude sees the result and continues — possibly calling another tool, or
   finally answering in text. This loop repeats until it stops asking for
   tools.

This is the entire mechanism behind "agents" — there's no magic beyond this
request/execute/respond loop.
"""

import anthropic
from src.config import ANTHROPIC_API_KEY
from src.tools import TOOLS, DISPATCH
from src.prompts import SYSTEM_PROMPT
from src.router import choose_model

client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

# Rough per-million-token prices in USD, for a running estimate only.
# These WILL go stale — check docs.claude.com for current pricing before
# relying on this for anything client-facing.
PRICE_PER_MTOK = {
    "claude-haiku-4-5-20251001": {"input": 1.00, "output": 5.00},
    "claude-sonnet-5": {"input": 3.00, "output": 15.00},
}


class UsageTracker:
    def __init__(self):
        self.total_input = 0
        self.total_output = 0

    def add(self, usage):
        self.total_input += usage.input_tokens
        self.total_output += usage.output_tokens

    def report(self):
        print(f"[usage] input_tokens={self.total_input} output_tokens={self.total_output} (session total)")


usage = UsageTracker()


def run_turn(messages: list) -> list:
    """Run one full turn, including any tool-use round trips, and return the
    updated message list."""
    last_user_text = ""
    if messages and isinstance(messages[-1]["content"], str):
        last_user_text = messages[-1]["content"]

    model = choose_model(last_user_text)
    print(f"[router] using {model}")

    while True:
        response = client.messages.create(
            model=model,
            max_tokens=1024,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=messages,
        )
        usage.add(response.usage)
        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason != "tool_use":
            for block in response.content:
                if block.type == "text":
                    print(f"\nAgent: {block.text}\n")
            break

        tool_results = []
        for block in response.content:
            if block.type == "tool_use":
                fn = DISPATCH.get(block.name)
                try:
                    result = fn(**block.input) if fn else {"error": f"unknown tool {block.name}"}
                except Exception as e:
                    result = {"error": str(e)}
                tool_results.append(
                    {
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": str(result),
                    }
                )
        messages.append({"role": "user", "content": tool_results})

    usage.report()
    return messages
