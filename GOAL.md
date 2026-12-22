# DDM-01-C · Prove lazy lookup behavior independently

**Status** — Supporting

Coordinate through ddm-core DDM-01. Pin the governing spec and tested core revision. Keep expected fixture outputs independent of the implementation under test.

## Required outcomes

1. Extend or reuse the 10.3.1–10.3.3 corpus for bounded section/reference lookup, nested views, sequences, collections and blobs. Include a valid early value followed by malformed data. Specify distinct lookup and full-validation outcomes.
2. Include out-of-range and missing references, budget exhaustion, eviction with a retained view, invalidation and repeated warm reads. Record expected outcomes and read bounds before running the core adapter.
3. Run corpus validation and the adapter against the delivered core. Record case IDs, expected versus actual results, commands and revision set. Demonstrate the runner detects a deliberately wrong expectation in a temporary copy. Keep candidate definition, observed execution and independent approval separate.

## Completion

Deliver passing scoped cases and reproducible runner evidence on main. No self-approval of 10.3.4 or blanket conformance claim.

Only the [ddm-core coordinator](https://github.com/YoungLionOrganization/ddm-core/blob/main/GOAL.md) closes this supporting assignment. Preserve its evidence and reset this file when the shared revision set passes. Return to the coordinator without completing its Codex thread.

Follow [RULES.md](RULES.md) for evidence, interruption and reset. Only the listed outcomes are in scope. [ROADMAP.md](ROADMAP.md) supplies the detailed contracts.
