"""
Decides which model handles a given turn: Haiku for routine/mechanical
requests, Sonnet for anything that needs real reasoning about relationships,
priorities, or ambiguity.

Deliberately simple keyword matching, not another model call — using an LLM
to decide which LLM to use would spend tokens to save tokens. Refine these
heuristics once you see real usage patterns (e.g. route by which tool the
previous turn used, or escalate only after Haiku seems unsure).

See docs/MODEL_STRATEGY.md for the reasoning behind this.
"""

from src.config import MODEL_FAST, MODEL_SMART

REASONING_SIGNALS = [
    "who should", "workload", "overloaded", "priorit", "dependen",
    "relationship", "team dynamic", "conflict", "bottleneck", "recommend",
    "should we", "reorganize", "re-organize", "plan the", "trade-off", "tradeoff",
]


def choose_model(user_message: str) -> str:
    text = (user_message or "").lower()
    if any(signal in text for signal in REASONING_SIGNALS):
        return MODEL_SMART
    return MODEL_FAST
