# Contribution rules

Before starting, inspect the Git history, working tree, source requirement and roadmap acceptance criterion. Review and verify directly related fixture, code, test and documentation changes together. Commit each meaningful step as soon as it is complete. Use short English Conventional Commits messages. Exclude temporary output and secrets.

Develop substantial changes on a separate branch. Record the relevant test and build results before opening a pull request. Respect branch protection and preserve the incremental history. Rewrite history only when explicitly requested or required by repository policy.

For a format change, link the specification decision and the affected conformance case. State the target profiles, layouts, versions and supporting evidence in the pull request. Record unresolved interpretation questions in the specification decision log. Keep candidate fixtures clearly marked until the governing rule is approved.

Review expected values independently of the implementation that produced the bytes. Preserve the inputs and expectations used by published reports. When either changes, identify the replacement revision and explain which previous results it affects.

## Mandatory targeted architecture context

Read the [shared preamble](ARCHITECTURE.md#L1-L41) once; select relevant [ROADMAP.md](ROADMAP.md) stable IDs and fetch only their linked architecture lines plus ancestors and applicable spec/fixture sections. Never load full architecture by default. Use [open decisions](docs/OPEN-DECISIONS.md) and exact pinned core/spec context. Candidate definition, independent approval, observed result and release claim are distinct. Section 16 ticks mean scenario definitions exist only. No check of an implementation or approval requirement without independent evidence. After architecture edits run `python3 tools/sync_roadmap_refs.py`; before commit run `python3 tools/sync_roadmap_refs.py --check`. Stable IDs survive line shifts; keep roadmap synchronized in the same commit. Preserve atomic Conventional Commits and never activate proposed types based on candidate design.
