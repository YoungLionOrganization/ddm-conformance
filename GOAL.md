# DDM-03-C · Independent BlobDDM range and streaming tests

**Status** — Supporting. **Coordinator** — [DDM-03 in ddm-core](https://github.com/YoungLionOrganization/ddm-core/blob/main/GOAL.md).

Follow [AGENTS.md](AGENTS.md), [RULES.md](RULES.md), [ROADMAP.md](ROADMAP.md) 10.5.1–3 and [DDM-03-S](https://github.com/YoungLionOrganization/ddm-spec/blob/main/GOAL.md). Preserve LGPL-3.0-only. Pin the spec and tested Core revisions.

1. Define stable case IDs and independent expected bytes, offsets, outcomes and resource bounds before running Core. Use small literal vectors and a deterministic nonuniform range generator with checked arithmetic. Never derive the oracle by round-tripping through Core.
2. Exercise an adapter linked against the installed public API. Compare sequential and parallel outputs on seekable, short-read and nonseekable sources. Include empty and partial final chunks, cross-chunk reads, EOF, a logical source over 4 GiB, budget limits, cancellation, sink failure, malformed input and a damaged middle chunk. Keep the large case outside routine CI if necessary and record its actual run.
3. Cover raw data and the supported codec/provider configurations with enabled and disabled builds. Verify existing authenticated streaming behavior with approved fixtures. Report provider absence separately from success. Exercise ordering under delayed work and guard against whole-blob buffering.
4. Deliver a machine-readable report and repeatable commands. In a disposable copy, change one expected byte and verify the runner fails. Keep the 397-case baseline and the lazy and mapped suites intact. Coordinate CI integration and exact pins with Core. Do not approve untested profiles.

Run corpus lint, runner self-tests, the new adapter checks and `python3 tools/sync_roadmap_refs.py --check`. Preserve evidence outside GOAL.md. Only the DDM-03 coordinator resets this file after all three deliveries and relevant CI pass. Do not end the parent thread.
