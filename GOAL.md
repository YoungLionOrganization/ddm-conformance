# DDM-02-C · Independently test mapped access and publication

**Status** — Supporting · **Coordinator** — [DDM-02 in ddm-core](https://github.com/YoungLionOrganization/ddm-core/blob/main/GOAL.md)

Follow [AGENTS.md](AGENTS.md), [RULES.md](RULES.md) and [ROADMAP.md](ROADMAP.md) 10.3.1–10.3.3 and 10.4.1–10.4.4. Pin the spec and tested core. Derive expected bytes, results, limits and errors independently before running the adapter.

## Required outcomes

1. Expose reproducible build and run commands for the 19 DDM-01 lazy observations. Coordinate with core CI so provider-enabled and provider-disabled jobs actually execute them. Preserve the original corpus and its 397 cases. Keep new observations separately counted.
2. Build a runnable mapped adapter against the public C++ API. Compare mapped and forced-buffered results for empty, unaligned, boundary-spanning and large-offset reads, typed values, invalid ranges, resource exhaustion and mapping failure. Verify retained slices after reader destruction and window turnover. Include read and retained-byte bounds.
3. Test private edits, resize, abort, validated publication, rollback and cleanup with disposable files. Check CREATE_ONLY, conditional replacement and explicit replacement. Include competing writers and equal-size, equal-timestamp changes. Verify old and new views independently. Trace platform-specific unsupported results to the contract.
4. Supply stable case IDs and a machine-readable observation set for DDM-02-R. Include source identity, outcome and preserved metadata bytes where applicable. Run a temporary incorrect expectation and verify the runner rejects it. Keep failing controls out of the committed passing corpus.

## Handoff

Run corpus validation, runner self-tests, adapter checks and `python3 tools/sync_roadmap_refs.py --check`. Record exact revisions, commands, actual platform results and any unsupported scenarios. Distinguish execution from formal approval. Deliver on main. Only the DDM-02 coordinator resets this file after combined verification and successful applicable CI. Do not end the parent thread.
