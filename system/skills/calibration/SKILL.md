---
name: calibration
description: Calibrate communication and output preferences from examples, feedback, and prior accepted work.
---

# Calibration

Use this skill for the named lane in the current taxonomy. Route to sibling skills when the request crosses ownership boundaries, and preserve local rules over external guidance when they conflict.

Use `scripts/calibration_log.py` to add or inspect explicit calibration records. It never infers preferences silently from unrelated activity.

See [`../../../skills-chaining-map.md`](../../../skills-chaining-map.md) for the complete skills-chaining graph.

## Chain Rules

- Chain to `personalize` only when an explicit preference is approved for the selected scope.
