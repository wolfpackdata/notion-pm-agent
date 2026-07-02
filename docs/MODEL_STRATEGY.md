# Model strategy: keeping token spend down

## The two models this agent uses

- **`claude-haiku-4-5-20251001`** — fast and cheap. Handles the majority of
  turns: creating a task, listing team members, pulling a database schema,
  straightforward CRUD-style requests. Most of what a "project manager agent"
  actually does day to day is mechanical, not deeply reasoning-heavy — Haiku
  is plenty for that.
- **`claude-sonnet-5`** — reserved for turns that require real reasoning:
  interpreting team workload, spotting bottlenecks, resolving ambiguous
  requests, or anything where getting it wrong costs more than the extra
  tokens would.

Deliberately not using Opus/Mythos-tier models here — this agent's job
doesn't need frontier-level reasoning, and that tier costs meaningfully more
per token. Save it for tasks that actually justify it.

## How routing works right now

`src/router.py` uses simple keyword matching on the user's message — no
extra model call. This matters: if you used an LLM call just to *decide*
which LLM should handle the turn, you'd be spending tokens to save tokens,
which is backwards. Keyword/heuristic routing costs nothing.

This heuristic is deliberately crude to start. As you see real usage, refine
it — e.g., route by which *tool* the previous turn used, or escalate to
Sonnet only after Haiku's response looks uncertain (asks a clarifying
question, returns an error).

## Other habits worth adopting early

- **Track usage every session.** `agent.py`'s `UsageTracker` prints
  input/output tokens after every turn. Cross-check this occasionally
  against your real usage at console.anthropic.com — that's ground truth,
  the in-script estimate is just a sanity check.
- **Cap `max_tokens`.** Set it to what a normal response actually needs
  (1024 is a reasonable ceiling for this use case), not an arbitrarily high
  number "just in case."
- **Prompt caching is worth learning next.** Your system prompt and tool
  definitions get sent on every single turn — that's real recurring cost.
  Anthropic's prompt caching feature lets repeated context (like a stable
  system prompt) be billed at a steep discount on cache hits. Not wired up
  in this starter scaffold on purpose — get the basic loop working first —
  but it's the single highest-leverage optimization once this is running for
  real, especially across many client instances. See
  docs.claude.com/en/docs/build-with-claude/prompt-caching.
- **Re-check pricing before you rely on cost estimates.** Prices and model
  names change; the numbers hardcoded in `agent.py`'s `PRICE_PER_MTOK` are a
  snapshot, not a guarantee. Check docs.claude.com for current numbers before
  quoting a client on cost.
