---
name: hardware-verification
description: Assess prototype measurements against hardware requirements, isolate discrepancies across revisions and prepare a retest record.
---

# Review prototype verification data

Last updated: 2026-12-29

Fix the as-built configuration before interpreting results. Record board and part revision, build identifier, firmware, fixture revision, instrument identity and calibration status. Preserve original traces read-only. Work from existing evidence or a safe simulation.

1. Map each requirement to an approved verification method, test conditions, limits, units, sample count and decision rule before scoring. Use the [NASA requirements verification matrix](https://www.nasa.gov/wp-content/uploads/2018/09/nasa_systems_engineering_handbook_0.pdf#page=211) as a structural example.
2. Check time bases, clipping, resolution, probe effects, uncertainty and environment against the planned conditions. Keep invalid samples with a reason. Separate measured, computed and simulated channels.
3. Compare like revisions and one controlled difference at a time. If an observation crosses a boundary once uncertainty is included, apply the agreed decision rule. Without one, report the ambiguity. Preserve failures when a later run passes.
4. Record the narrowest discriminating check, expected outcomes under competing explanations and the affected requirement IDs. Return an inconsistent interface to hardware-architecture. Use quality-assurance for cross-system evidence review.

Do not power equipment, override protection, flash firmware or authorize a release through this review. A qualified operator must own any physical procedure and its stop conditions.

Use the [worksheet](templates/worksheet.md) for a handoff or check the [worked example](examples/case.md) for a boundary case.

## Chain Rules

Select only the relevant handoff. Return the supporting evidence and any open question to the caller.

- `hardware-architecture`
- `quality-assurance`
