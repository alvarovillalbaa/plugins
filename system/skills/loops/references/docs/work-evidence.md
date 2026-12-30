# Work evidence contract, version 1

Use this contract when work changes owner, crosses a graph edge, is independently
assessed, or is written to an operating record. The instruction package supplies
the method. The organization's source map supplies context and record ownership.
The current invocation or authorized automation supplies execution authority.

Start from [work-evidence.template.json](../work-evidence.template.json) and use
[claim-ledger.template.json](../claim-ledger.template.json) for contested claims.
Templates are examples, not schemas accepted by a remote service. Keep native
field names and the existing `CANONICAL_TRANSITION_JSON` envelope when required.
Adapt these fields into that envelope; do not rename native fields to fit this
template, invent a canonical ID, or infer write authority from a completed form.

Carry the work/finding identity, source revision or retrieval date, artifact
revision, current owner and next owner, authorized scope, acceptance criteria,
approval gates, verification performed, artifact destinations, and unresolved
questions. An unknown identity remains null until the owning system returns it.
A successful write is followed by a readback of the exact target and version.
If the response is ambiguous, record `unknown`; inspect before retrying a mutation.

For consequential or disputed work, Explore collects evidence and alternatives;
a fresh Assess session evaluates the same version against predeclared criteria;
Work acts within the accepted scope. Hand over source evidence, dissent, and
limitations rather than the prior agent's verdict. The assessor records supported,
unsupported, and uncertain claims. Changed sources or artifacts invalidate the
affected assessment and downstream handoffs. Independence is a session/role
choice; a checklist or another persona in the same session does not prove it.

Reduce overhead by keeping routine low-risk preparation together. Split when
the author would certify their own success, a decision is consequential, or
independent evidence can change the outcome. The recipient must accept the
handoff, including an owner and next step; producing a packet alone is incomplete.

Operating records retain native required fields, links, enum values, ownership,
and evidence. A note containing an ID does not prove the associated record exists.
Keep source truth separate from task history and from derived reports. Never
turn unread, metadata-only, stale, or inaccessible sources into evidence claims.

Before combining personal and organizational context, record subject, owning
organization, purpose, allowed recipients, disclosure boundary, freshness, and
promotion destination. Shared contacts may have separate personal and company
relationships. Explicitly authorize each disclosure; membership in both contexts
does not grant transfer rights. Keep private values in approved local adapters,
not portable plugins. Promotion follows the existing promotion matrix and human
approval for policy, memory, or sensitive material.
