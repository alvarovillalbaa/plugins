---
name: x-dms
description: Draft and refine X direct messages and reply-to-DM sales motions.
---

# X Dms

Use this skill for the named lane in the current taxonomy. Route to sibling skills when the request crosses ownership boundaries, and preserve local rules over external guidance when they conflict.

Use `scripts/check_dm.py` to validate a drafted DM against the lane's deterministic constraints. Human review remains required before sending.

See [`../../../skills-chaining-map.md`](../../../skills-chaining-map.md) for the complete skills-chaining graph.

## Chain Rules

- Chain to `prospect` if relevance is unclear or `follow-up` for a reply strategy. Preserve channel privacy.
