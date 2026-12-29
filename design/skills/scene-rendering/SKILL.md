---
name: scene-rendering
description: Create or upgrade 3D objects, real-time game scenes and rendered video shots with consistent lighting, materials, motion and performance checks.
---

# Improve a 3D rendering pipeline

Last updated: 2026-12-29

Translate requests for cinematic or AAA quality into a visual target, constraints and acceptance shots. Identify the engine, version, device, renderer, resolution, output color space, frame rate, memory budget and rights to the assets. Match the art direction. Preserve world scale, collisions, controls, camera logic, simulation and gameplay timing.

1. Capture the same camera path, seed, settings and gameplay inputs before and after changes. Include close and distant objects, a fast pan, a moving subject, a camera cut and the heaviest scene.
2. Inventory every visible asset class. Check scale, pivots, normals, tangents, UVs, silhouette and detail transitions. Author physically based materials with appropriate base color, roughness, normal detail and metallic response. Treat packed data maps as data and document any stylized exception.
3. For realistic lighting, align a permitted HDR environment with the key light. Ground objects with contact shadows, add atmospheric depth at scene scale and compare reflection methods against a reference view. Keep exposure stable while judging the changes.
4. Apply tone mapping and output conversion once. Check highlights, skin or neutral surfaces and dark detail. Add subtle bloom only where justified. Test temporal anti-aliasing and velocity-based motion blur in motion with a reduced-motion alternative.
5. Profile on target hardware. Compare frame times and memory at the same resolution. Reduce expensive effects selectively before reducing gameplay readability. For video inspect the decoded export, duration, color, cadence and first and last frames.

Use the [render review](references/render-review.md) for engine references, failure cases and fallbacks. Send gameplay changes to game-design, editorial assembly to video and unresolved bottlenecks to performance. Report unknowns and unsupported effects honestly.

Use the [worksheet](templates/worksheet.md) for a handoff or check the [worked example](examples/case.md) for a boundary case.

## Chain Rules

Select only the relevant handoff. Return the supporting evidence and any open question to the caller.

- `game-design`
- `video`
- `performance`
