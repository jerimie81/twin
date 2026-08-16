# AGENT.md — twin workspace override

Phase 0 is complete as an implementation gate by explicit operator
authorization. Detailed governance artifacts remain deferred follow-up work;
they are release gates for external actions, perception, deployment, and
emergency-related behavior, but they do not block Phase 1 offline coding.

- Do not block Phase 1 implementation on Phase 0 governance sign-off.
- Build every Phase 1 item that does not depend on an unresolved Phase 0
  decision: package layout, Provider abstract base + MockProvider, config
  with explicit provider selection, MemoryRecord lifecycle
  (proposed/approved/corrected/rejected/expired/exported/deleted),
  append-only audit log, data classification/routing policy, profile
  isolation (Twin vs Assistant namespaces, prompt registry, retrieval
  filters), the minimal Daily Review flow, and the required test suite
  (provider contract, mock-only offline, profile boundary, cross-profile
  retrieval, memory poisoning, deletion-residue, cloud-routing denial,
  audit completeness).
- Wire the four Provider adapters as pluggable: mock fully implemented;
  local/cloud/hybrid as stub adapters that fail closed with an explicit
  "not configured" error.
- Leave unresolved Phase 0 governance artifacts as a documented TODO tree under
  docs/governance/. Do not invent jurisdiction, product-owner identity,
  platform choice, or legal claims — those remain genuinely open.
- If a task requires an actual Phase 0 decision (e.g. writing real
  jurisdiction-specific legal content for the connector register), stop
  and ask instead of guessing. Everything else on the list above: proceed
  without asking.

## Execution contract

When the operator asks to begin building, do not stop after reading documents
or provide another planning-only response. Start Phase 1 implementation in
this workspace immediately:

1. Create the package layout and initial tests.
2. Implement the provider/configuration and mock foundation.
3. Implement profile, routing, memory, audit, and Daily Review boundaries.
4. Run focused tests after each slice and continue to the next slice.
5. Update PROJECT_PROGRESS.md with evidence only after code and tests exist.

Use `/home/redrum/.gemini/projects/twin` as the project root. Do not search the
entire filesystem with `find /`; inspect this workspace and its known child
paths. A tool-only turn is not a completed implementation: continue with the
next coding action or report a concrete blocking error.
