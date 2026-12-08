# Open conformance decisions and blockers

2026-12-08. These are corpus/evidence decisions, not wire code allocations. Preserve stable CD IDs and resolved history; cross-reference the governing ddm-spec decision and core [open wire decisions](https://github.com/YoungLionOrganization/ddm-core/blob/20e4b67577734e02938afcfad33efab263c5ca994a61522524470786c1a24185/docs/WIRE-DECISIONS-OPEN.md). All entries OPEN at baseline.

| ID | Decision / blocker | Roadmap | Required closure |
| --- | --- | --- | --- |
| CD-001 | Corpus approval and immutable fixture revisions | 1.1, 2.1 | Independent reviewer, approved specification pin and expected value/error worksheet; supersession and release policy. |
| CD-002 | Complete required layout/profile/operation matrix | 1.1, 6–11, 14.1 | Exact scope for first reader/mixed Container and current nine-profile release; report all missing capabilities. |
| CD-003 | Versioned manifest and typed result schema | 2.1–2.2, 3.1–3.2 | Validate all fields, explicit semantic values/errors, context, limits, actual operation status and backward compatibility. |
| CD-004 | Oracle independence and canonical identity | 2.2, 5.1–5.2 | Independent derivation, exact typed/physical/canonical distinction, approved equality, no core-only oracle. |
| CD-005 | Required/optional unknown features and error precedence | 4.1–4.2, 13.1 | Spec-defined framing/skip, required rejection, opaque preservation and diagnostic contract; no speculative error offsets. |
| CD-006 | Legacy producer/reader and schema evolution matrix | 5.2, 13.1 | Pinned versions, old/new directions, exact preservation, migration and rejection policy. |
| CD-007 | Provider/configuration and adapter coverage | 3.1–3.2, 12.1 | Explicit capability handshake, conditional results, missing adapter/provider not PASS, independent provider vectors. |
| CD-008 | Release report schema and fail-closed gate | 14.1 | Spec/corpus/core pins, all required approved cases, actual outcomes, platform/compiler/provider/limits, reviewer and report hash. |
| CD-009 | Bounds, resource, fuzz and fault harness | 4, 12, 14.2 | Bounded subprocess and allocation policy, reproducible malformed cases and separate crash evidence. |
| CD-010 | COLOR conformance (core WD-031–036) | 5.3 | No activation until reviewed 0x0A allocation, full LEN slot selector semantics, dynamic/fixed context, exact descriptors and independent vectors. RAM layout separate. |
| CD-011 | UUID conformance (core WD-037–039) | 5.4 | Proposed 0x0B, RFC 16 octets, actual LEN, key/variant/generation policy and independent fixtures. |
| CD-012 | GRADIENT conformance (core WD-040–043) | 5.5 | Proposed 0x0C, actual outer LEN, approved typed tuple/list grammar and COLOR dependency, analytical evaluation and exact source preservation. |
| CD-013 | Advanced profile grammar gates | 11.1–11.11 | One reviewed grammar/version and independent complete-file positive/negative set per profile; no approval of historical examples. |
| CD-014 | Persistent identity, semantic delta and catalogs | 5.2, 9, 10 | Wait for reviewed grammar for stable references, scope, catalog/retention, semantic patch and mutation rules. |
| CD-015 | Authentication, signatures and durable publication | 12 | Independent oracle, provider/trust/context/nonce policy, fault boundaries, no plaintext exposure or fake crash claim. |
| CD-016 | Benchmark and memory evidence protocol | 14.2 | Reproducible workloads, pinned builds, actual retained/peak/scratch/latency measurements; separate from wire conformance. |
| CD-017 | DB/runtime separation | 15 | Separate approved semantics, verifier/budget/durability and state/query oracle; no inference from wire reader PASS. |
| CD-018 | Existing candidate vector review backlog | 16.1–16.42 | All 42 base vectors/126 scenarios remain candidate at audit; independent review and actual pinned execution required. |

Resolution template: CD ID; approved spec decision/version; affected requirement and case IDs; expected semantics and compatibility; independent worksheet and bytes/digest; reviewer; actual run/report; status (OPEN/PROPOSED/APPROVED/SUPERSEDED/REJECTED); remaining gaps. Do not equate approval with execution.
