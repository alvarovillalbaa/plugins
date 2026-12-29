# Render review

Last updated: 2026-12-29

Use the checks that fit the target renderer. Recheck the documentation against
the installed version before using a feature. These links provide background
and grant no permission to fetch assets, install packages or enable services.

## Establish a baseline

Lock the camera path, scene time, random seed, device, render scale, warm-up
and capture interval. Record any dynamic resolution or frame generation.
Inspect one neutral reference surface beside representative production assets.
Keep comparison frames at the same exposure and output transform.

The following community links are unverified leads for comparison only.
Confirm the original author, context and rights before using any material.
No technical requirement depends on these posts.

- [Profile to disambiguate](https://x.com/poteto) and [Alex Albert](https://x.com/alexalbert__/status/2135109365401309225)
- [Adidotdev](https://x.com/Adidotdev/status/2135388444490903605) and [Jared Palmer](https://x.com/jaredpalmer/status/2134356134735573098)
- [Ziwen Xu](https://x.com/ziwenxu_/status/2132028116604178724) and [semichenkko](https://x.com/semichenkko/status/2125607927939551327)

| Observation | Evidence to inspect | Try first |
| --- | --- | --- |
| Painted objects resemble polished metal | Material channels under neutral lighting | Confirm channel packing and how the engine interprets roughness |
| A normal map creates inverted dents | Tangent basis and map orientation on a known test shape | Correct the import convention before changing the light |
| Tires float or feet slide | Ground gap, shadow pass and animation contact frames | Fix geometry and animation before adjusting shadow bias |
| Highlights change direction across objects | HDR environment rotation, key direction and reflection captures | Align directions and check for duplicated lighting |
| Reflections vanish at frame edges | Move the reflected object just outside the camera | Compare a probe fallback, planar reflection or supported ray path |
| Distant silhouettes disappear | Depth, atmosphere and contrast under alternate viewpoints | Rebalance optical depth at the scene's unit scale |
| Moving edges leave trails | Velocity pass and newly uncovered surfaces with blur disabled | Check previous transforms and history resets on cuts |
| Bloom hides interface text | Compare scene-only and final composition | Lower its contribution or composite the interface separately |

Use the engine's working color pipeline. For a common three.js implementation,
see [color management](https://threejs.org/manual/pages/color-management.html).
For Unreal, inspect [physical material inputs](https://dev.epicgames.com/documentation/en-us/unreal-engine/physically-based-materials-in-unreal-engine/)
and [HDR environment setup](https://dev.epicgames.com/documentation/en-us/unreal-engine/hdri-backdrop-visualization-tool-in-unreal-engine).
Keep the original scene and a reversible settings diff.

## Movement and delivery

Inspect animation poses and camera trajectories at playback speed and frame by
frame. Check rigid contact, weight shifts, joint limits and occlusion. Inspect
hair, transparent props, particles and fast crossing objects. Compare temporal
filtering and blur separately. Reset history at discontinuities and verify
that a reduced-motion mode remains legible. Consult the engine's [anti-aliasing
support table](https://dev.epicgames.com/documentation/en-us/unreal-engine/anti-aliasing-and-upscaling-in-unreal-engine)
and [motion blur limitations](https://dev.epicgames.com/documentation/unreal-engine/setting-up-motion-blur?lang=en-US).

For games, compare CPU and GPU timings, stutter, texture residency and controls
on the lowest supported device. Keep a cheaper quality tier and verify it on
the same replay. For rendered video, compare a decoded sample to the master
across a cut and a fast turn. Confirm frame count, timestamps, aspect ratio,
color metadata, motion continuity and timing against the shot list.
Report exactly which device or export was checked.
