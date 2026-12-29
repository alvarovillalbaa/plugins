---
name: syndication
description: Adapt finished content for channel-specific distribution, reposting, newsletter, social, and campaign syndication.
---

# Syndication

Use this skill for the named lane in the current taxonomy. Route to sibling skills when the request crosses ownership boundaries, and preserve local rules over external guidance when they conflict.

Use `scripts/check_canonical.py` to verify canonical-link declarations before syndicating web content. It is an on-demand validator, not a lifecycle hook.

See [`../../../skills-chaining-map.md`](../../../skills-chaining-map.md) for the complete skills-chaining graph.

## Chain Rules

- Chain to `technical-seo` if canonical URLs conflict or `repurposing` when a channel requires a distinct edition.
