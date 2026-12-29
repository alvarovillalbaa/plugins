---
name: aerospace-verification
description: Audit requirement coverage, evidence applicability and unresolved findings across civil aircraft configurations or simulation releases.
---

# Trace civil aerospace verification evidence

Last updated: 2026-12-29

Identify the governing program, applicable authority, approved requirement set, intended use and reviewer. Verify current primary materials before any regulatory claim. The [FAA aircraft certification portal](https://www.faa.gov/aircraft/air_cert) applies to US context. Use the [NASA verification matrix example](https://www.nasa.gov/wp-content/uploads/2018/09/nasa_systems_engineering_handbook_0.pdf#page=211) for organization only.

1. Assign each claim its source revision, acceptance criterion, approved method, configuration, environment and evidence owner. Separate intended-use validation from verification against specified requirements.
2. Check article identity or simulation version, calibration or model validity, data provenance, anomalies and scope. Trace every result to an immutable report section. Reject blanket transfer between variants.
3. Compare the current baseline against the verified one. Identify affected claims, dependent conclusions and unaffected evidence. Request a reviewed equivalence argument or new evidence for changed assumptions. Retain the original results.
4. Mark each claim supported within scope, failed, unresolved or excluded with rationale. Send a changed concept assumption to aircraft-concept. Use quality-assurance for independent coverage review.

Summarize unresolved safety implications and the responsible qualified reviewer. Do not issue release, flight-test, maintenance, airworthiness or certification approval.

Use the [worksheet](templates/worksheet.md) for a handoff or check the [worked example](examples/case.md) for a boundary case.

## Chain Rules

Select only the relevant handoff. Return the supporting evidence and any open question to the caller.

- `aircraft-concept`
- `quality-assurance`
