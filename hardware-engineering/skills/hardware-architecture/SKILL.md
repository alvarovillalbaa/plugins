---
name: hardware-architecture
description: Map an electronic product into functions, interfaces, design budgets and a bill of materials before prototyping or changing components.
---

# Define a hardware architecture

Last updated: 2026-12-29

Set the product revision, intended use and environment. Collect authorized drawings, board revisions, firmware assumptions, manufacturer data sheets and errata. For reverse engineering of owned hardware, infer functions from visible markings and approved records, track alternative identifications and leave access controls intact.

1. Translate needs into measurable requirements with units and acceptance limits. Sketch the signal, power and data paths. Give each interface an owner and mark the boundary with software and enclosure design.
2. Build an interface table. Include direction, connector orientation, protocol, timing, supply domains, tolerances, operating modes and failure behavior. Distinguish recommended conditions, absolute limits and typical values using the exact part suffix and document revision.
3. Reconcile resource budgets by simultaneous mode. Include conversion losses, startup, sleep, peak load, thermal constraints and uncertainty. List every assumed quantity and flag missing limits. Test for conflicts when one subsystem is unavailable.
4. Compare alternatives on the same requirements. Link each bill-of-materials line to a function and identify substitutes that need validation. Send enclosure fit to mechanical-design, supplier risk to sourcing and acceptance evidence to hardware-verification.

Use [NASA's systems engineering handbook](https://www.nasa.gov/reference/systems-engineering-handbook/) for interface and requirements methods as applicable. A paper comparison does not clear a physical change. Require qualified review of safety-critical, high-energy or uncertain interfaces.

Use the [worksheet](templates/worksheet.md) for a handoff or check the [worked example](examples/case.md) for a boundary case.

## Chain Rules

Select only the relevant handoff. Return the supporting evidence and any open question to the caller.

- `hardware-verification`
- `mechanical-design`
- `sourcing`
