---
name: game-design
description: Design an original game mechanic or playable prototype, tune progression and verify player feedback, controls and restart behavior.
---

# Build and test a playable loop

Last updated: 2026-12-29

Ask what the player should learn or feel and confirm target device, input modes, motion preferences and the intended session length. Identify mechanics worth borrowing as general ideas. Build original worlds, assets, characters, levels and sounds or use supplied authorized material. State what is out of scope.

1. Write one repeatable loop. Specify the cue, choice, immediate response, consequence, new information and next decision. Name one trade-off that makes two choices defensible. Remove actions that never affect the outcome.
2. Sketch the smallest playable space. Define start, active play, pause, failure, success and retry. Make transitions explicit. Specify how inputs, score, timers and saved progress behave on focus loss and restart.
3. Build a playable slice before expanding content. Separate simulation time from rendering. Test collision limits, fast inputs, missed frames, pause and restart with the same initial conditions. Avoid scoring twice or taking damage during a pause.
4. Teach one rule per early challenge. Give immediate visual feedback, an alternative to sound-only cues and a way to reduce motion. Check readability, reachable controls and difficulty across supported devices.
5. Record a short replay or step log. Observe whether a new player understands the consequence without coaching. Change one variable at a time and replay the same cases. Report measured outcomes separately from design expectations.

Use scene-rendering for assets and lighting, accessibility for alternate input or perception needs and testing for repeatable regressions. A screenshot alone cannot prove the game is playable.

Use the [worksheet](templates/worksheet.md) for a handoff or check the [worked example](examples/case.md) for a boundary case.

## Chain Rules

Select only the relevant handoff. Return the supporting evidence and any open question to the caller.

- `scene-rendering`
- `accessibility`
- `testing`
