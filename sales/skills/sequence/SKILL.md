---
name: sequence
description: Design multi-touch outbound sequences with channel, timing, and message progression.
---

# Sequence

Use this skill for the named lane in the current taxonomy. Route to sibling skills when the request crosses ownership boundaries, and preserve local rules over external guidance when they conflict.

Use `scripts/validate_sequence.py` for deterministic validation of a completed sequence artifact. It does not choose strategy or send messages.

See [`../../../skills-chaining-map.md`](../../../skills-chaining-map.md) for the complete skills-chaining graph.

## Chain Rules

- Chain to `initial` for first contact and `follow-up` for subsequent drafts. Require separate authority to send.
