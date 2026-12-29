---
name: collateral
description: Create and adapt sales collateral, one-pagers, battlecards, case-study briefs, and buyer-facing enablement material.
---

# Collateral

Use this skill for the named lane in the current taxonomy. Route to sibling skills when the request crosses ownership boundaries, and preserve local rules over external guidance when they conflict.

Use `scripts/collateral_inventory.py` to inventory collateral files deterministically before identifying gaps. It is an on-demand helper, not a lifecycle hook.

See [`../../../skills-chaining-map.md`](../../../skills-chaining-map.md) for the complete skills-chaining graph.

## Chain Rules

- Chain to `commercial-docs` for a proposal with commercial terms and `technical-sales` for evidence about integrations.
