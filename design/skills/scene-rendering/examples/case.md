# Improve a 3D rendering pipeline · synthetic example

Last updated: 2026-12-29

> Give a real-time city scene cinematic lighting at 60 fps. A fast camera turn makes railings smear.

Budget about 16.7 ms per frame at 60 fps. Capture the same turn with temporal history and blur toggled independently. Check the railing velocity buffer and newly revealed background. If only blur causes the smear, reduce it or offer an off setting. Verify the fix at the same resolution, replay the controls and inspect frame-time spikes before reporting the target met.

## Outside this scope

> Write copy for an existing campaign video.

Use the content owner for copy without changing the rendering pipeline.
