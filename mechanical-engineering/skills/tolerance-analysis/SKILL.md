---
name: tolerance-analysis
description: Compute dimensional stack limits and assess whether an assembly clearance is demonstrated by drawings or inspection evidence.
---

# Evaluate fit and dimensional variation

Last updated: 2026-12-29

Locate the controlled drawing, applicable standard and edition, datum scheme, units, mating state and functional limit. For geometric controls, verify the actual specification and inspection method. The [ASME Y14.5 overview](https://www.asme.org/codes-standards/find-codes-standards/y14-5-dimensioning-tolerancing) identifies a possible convention. It does not replace a project standard.

1. Draw a closed dimension chain along the functional direction. Record signed contributors, shared dimensions, thermal condition, coatings and inspection assumptions. Cancel repeated terms algebraically before computing extremes.
2. For an independent linear stack, use the lower bound of added dimensions and upper bound of subtracted ones for minimum clearance. Reverse for maximum. Check both against the allowed interval and verify the limiting combination by substitution.
3. Flag dependencies, deformation and geometric errors that invalidate a simple scalar stack. Use a statistical model only with supported distributions, covariance and process evidence. Report its assumptions separately from worst-case bounds.
4. Rank contributors by sensitivity and achievable change. Separate process capability from measurement uncertainty. Return geometry changes to mechanical-design and any supplier capability question to sourcing.

Deliver the chain, limiting case, inspection gap and options for qualified review. Do not issue manufacturing acceptance or alter the controlled drawing.

Use the [worksheet](templates/worksheet.md) for a handoff or check the [worked example](examples/case.md) for a boundary case.

## Chain Rules

Select only the relevant handoff. Return the supporting evidence and any open question to the caller.

- `mechanical-design`
- `sourcing`
