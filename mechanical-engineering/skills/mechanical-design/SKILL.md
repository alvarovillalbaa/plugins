---
name: mechanical-design
description: Turn a physical function into candidate mechanisms, load paths, interfaces and a reviewable mechanical design decision.
---

# Develop a mechanical concept

Last updated: 2026-12-29

Define what moves, what stays fixed, required service life, operating environment, loads and interfaces. Record the drawing or model revision, coordinate frame, units and sources. Where a requirement is absent, mark it unknown before screening ideas.

1. Sketch the assembly states and degrees of freedom. Trace forces from applied load through supports, note constraints and identify possible interference, pinch points and wear paths. Include assembly and service access.
2. Compare mechanically distinct concepts against the same required envelope, mass, stiffness, manufacturing process and repair constraints. Include a simple baseline. Identify a failure mode that would disqualify each option.
3. Estimate a governing quantity with explicit units, assumptions and boundary conditions. Compare to an independent estimate or known limiting case. State where the simplified model breaks down. Never invent material properties or allowable loads.
4. Mark interfaces requiring tolerance-analysis or electronic packaging input from hardware-architecture. Provide annotated views or a dimensioned sketch, a trade table and the next observation that could overturn the choice.

For formal drawing conventions verify the contracted standard and edition, such as [ASME Y14.5](https://www.asme.org/codes-standards/find-codes-standards/y14-5-dimensioning-tolerancing). Leave physical tests, fabrication and safety-critical acceptance to the authorized engineering owner.

Use the [worksheet](templates/worksheet.md) for a handoff or check the [worked example](examples/case.md) for a boundary case.

## Chain Rules

Select only the relevant handoff. Return the supporting evidence and any open question to the caller.

- `tolerance-analysis`
- `hardware-architecture`
