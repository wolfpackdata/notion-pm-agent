"""
Quick CLI to talk to the Notion Project Manager agent.

Run:
    python main.py

Type 'quit' to exit.
"""

from src.agent import run_turn


def main():
    messages = []
    print("Notion Project Manager — type 'quit' to exit\n")
    while True:
        user_input = input("You: ").strip()
        if user_input.lower() in ("quit", "exit"):
            break
        if not user_input:
            continue
        messages.append({"role": "user", "content": user_input})
        messages = run_turn(messages)


if __name__ == "__main__":
    main()
