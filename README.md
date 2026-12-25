# ddm-conformance

This repository defines the implementation-independent evidence for DDM reader, writer and interoperability claims. The first reader claim covers every required layout in StandardDDM, SchemaDDM and PackedDDM. Each profile needs its own result. The specification owns the grammar, identifier assignments and compatibility rules.

The current manifest contains 74 candidate vectors, 397 scenarios and 701 assertions. Run `python3 tools/lint_corpus.py` to recount them. The architecture audit preserves its earlier baseline. See the [local provider runs](docs/PROVIDER-RUNS.md) for observed results. A reviewed fixture release and independent implementation reports are still required.

| Document | What to look up |
| --- | --- |
| [Master architecture](ARCHITECTURE.md) | Independent oracle, all 20 profiles, logical types, runner and review/release contracts |
| [Granular roadmap](ROADMAP.md) | Stable requirement IDs, exact architecture line links and candidate inventory |
| [Open conformance decisions](docs/OPEN-DECISIONS.md) | Spec dependencies, review, compatibility and release blockers |
| [Design](DESIGN.md) | Worked binary examples, invariants, expected errors and evidence design |
| [Contribution rules](AGENTS.md) | How to review, verify and commit changes |
| [Delivery plan](docs/DELIVERY-PLAN.md) | Cross-repository milestones and the first provider coverage iteration |
| [Program roadmap](https://github.com/YoungLionOrganization/ddm-spec/blob/main/ROADMAP-PROGRAM.md) | Dependencies and milestones across DDM repositories |
| [Specification decisions](https://github.com/YoungLionOrganization/ddm-spec/blob/main/DECISIONS.md) | Approved reader scope and open framing, identifier and writer decisions |


## Reproducible candidate inputs

```sh
python3 tools/export_inputs.py inputs.zip
python3 tools/export_inputs.py --verify inputs.zip
```

Use a new output name on a filesystem supporting hard links. Both commands
print the package SHA-256. Keep that digest and the repository revision
with the results. Verification rebuilds the package from this checkout
and compares every byte without extracting the supplied archive.

`index.json` maps case IDs and command placeholders to uncompressed binary
members, lengths and SHA-256 digests. Primary inputs include case mutations.
Auxiliary files retain their original bytes. The index carries review state,
effective profile, spec revision and manifest digest. Use the matching
`fixtures/cases.json` for the expected operations. This export does not
approve fixtures or assert implementation compatibility.

## Independent C++ API checks

The schema edit commands require Core commit `1e8ed93` or later. The list visitor requires `a60a90e` or later. Indexed reverse reads require `697efef` or later. Migration previews require `2da4b86` or later. Cross-field rules require `106828c` or later. Packed UINT choices require `0358853` or later. Stored section streams require `8643b93` or later. Streaming construction requires `dcdeff0` or later. Section replacement requires `97e9d45` or later.

Build and install a pinned DDM Core revision using CMake, then build the
adapter against that installation. The adapter checks the same pinned
expectations as the CLI runner and uses the public package interface.

```sh
cmake -S tools/adapter -B build-adapter -DCMAKE_PREFIX_PATH=/path/to/ddm-install
cmake --build build-adapter
python3 tools/run_vectors.py --cli /path/to/ddm-install/bin/ddm-inspect \
  --adapter build-adapter/ddm-conformance-adapter
```

Use a build with file mapping enabled for the mapped-view lifetime case.
Select `--openssl`, `--zstd`, `--lz4` and `--deflate` to match the providers
in the Core build. A run without the adapter reports its cases as
`NOT_TESTED`. The JSON report identifies both executables by their SHA-256.

### Provider selection in JSON reports

For each executable case, combine the report's `manifest_sha256`, case ID
and zero-based `assertion_index` to locate the original assertion. Each index
appears once, either in `operations` or in `excluded_assertions`. Exclusions
record the required `when` flags and the reason for skipping the assertion.
Compare them with the top-level `providers` flags supplied by the caller.
Add `--verify-providers` to run `providers` on the CLI and each supplied
adapter before executing cases. Both must report the four expected JSON
booleans. An unsupported command, timeout, invalid response or mismatch
stops the run with exit code 2 before writing a report. Use a fresh report
path for each run. The `observed_providers` object records responses by
executable and stays empty for legacy runs without verification (CD-007).

Exclusions do not count toward the case result. An empty selection is an
`ERROR`. A selected operation without its executable remains `NOT_TESTED`.

### Reading coverage

The JSON report keeps the case-level `summary` and adds `coverage` rows
grouped by effective profile, format version, layout and review status.
Each row counts cases and selected operations separately. Provider
exclusions have their own count. Missing dimensions on
declared `NOT_TESTED` cases appear as `null`.

Reports record `runner_sha256`, `validator_sha256`, `execution_timeout_seconds`
and `stream_limit_bytes`. Each command and provider probe gets ten seconds
and a separate 1 MiB limit for each of stdout and stderr. Exceeding a limit
fails the probe or records an operation error. On POSIX systems cleanup
targets the process group. On Windows it targets the immediate command.
Run untrusted software only in an isolated environment.
The runner loads the same checked cases as the linter. A missing provider
branch stops execution before any fixture command runs. A passing candidate
row still needs independent review. An absent profile has no recorded observations.

### Operation matrix

Pass `--matrix coverage.md` to the runner to render the JSON
`operation_matrix` as Markdown. Each provider build gets its own table.
Rows separate profile, format version, layout and review state. Cells
distinguish direct reads, writes, validation and other operations. Analysis,
conversion, mutation and unclassified commands stay in Other. For example,
applying a delta does not demonstrate a delta writer.

The first number counts selected checks. The number in parentheses counts
those expecting a nonzero exit. `PASS 2 (2)` means two expected rejections
and no positive example. A cell with no selected checks reads `NOT_TESTED`.
A missing executable also produces `NOT_TESTED` with its selected counts.
An error takes precedence over a failure, then missing evidence and finally
a pass. JSON retains every count and the provider exclusion reasons.
A passing cell covers its selected checks only. Entirely absent layouts
still require comparison against the specification.

### Audit candidate coverage across builds

Extract each CI artifact's JSON into a separate directory. Use the same
manifest revision as the runs and supply the full tested Core commit.

```sh
python3 tools/audit_coverage.py --implementation-revision "$CORE_SHA" \
  disabled/conformance-results.json enabled/conformance-results.json
```

The audit expects passing CLI and adapter reports with verified provider
flags. Use the same runner file bytes and execution timeout as the audit
checkout. Both JSON coverage tables are required even when no Markdown
matrix was requested. The audit checks the case inventory, input hashes, manifest expectations,
operation indices, exclusions, totals, exact output text, error codes and
required file absence. Each operation records the SHA-256 of the primary
and auxiliary files after execution. If any source changes or disappears,
the runner fails the operation and skips subsequent commands in that case.
Use the matching audit revision for older reports without those digests.
For deterministic writer checks it recomputes the
expected digest from the pinned input and compares both recorded hashes. Every assertion must have run
in at least one supplied report. Older v1 reports may lack coverage rows.
This checks recorded coverage only. It cannot authenticate binaries,
recover the actual output files or establish independent fixture approval.

## License

This revision is licensed under the [GNU Lesser General Public License v3.0 only](LICENSE) (`LGPL-3.0-only`), except where separately noted. The LGPL incorporates the [GNU GPL v3](COPYING). Include both texts when redistributing this project.
