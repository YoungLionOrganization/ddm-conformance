# DDM Conformance — Master Architecture and Independent Evidence Contract

> Audit baseline: `7af0324d13546417cd1f9dce33b9e61286b3ecb75cbaa721a3eb154e920e5d37` (2026-12-08). Core architecture/reference baseline: `20e4b67577734e02938afcfad33efab263c5ca994a61522524470786c1a24185`. Manifest specification pin: `54794b8c401d15a8049cd33d59e1c215915940d66041fa10e52fe4c601215eaf`. This document is an engineering and evidence contract, not a new DDM wire specification or a test report.

## How to use this document

Read this shared preamble once, then select numbered leaf tasks in [ROADMAP.md](ROADMAP.md) and fetch their exact linked line ranges. Read the relevant ancestor requirements, pinned spec rule and fixture, not the entire document or historical drafts. Use [OPEN-DECISIONS.md](docs/OPEN-DECISIONS.md) for unresolved decisions and [DESIGN.md](DESIGN.md) for existing worked examples and historical brief. Cross-repository links pin the inspected core revision; before authoring a new fixture, verify the current approved specification and record the exact governing pin. The authoritative source is [ddm-spec](https://github.com/YoungLionOrganization/ddm-spec), especially its [decisions](https://github.com/YoungLionOrganization/ddm-spec/blob/main/DECISIONS.md), applicable bootstrap/1.1/schema/immutable grammar and approved revisions; then independent reviewed expectations; then engineering design. Never infer wire allocations from candidate core proposals or historical examples. If rules conflict, record a decision rather than changing expectations to match core output.

## Architecture model

```text
Approved versioned specification + independent worksheet/oracle
                   |
Immutable reviewed fixture bytes + manifest + expected typed outcomes
                   |
Corpus lint / capability matrix / candidate vs approved gating
                   |
Implementation-neutral runner -> CLI / public API adapter(s)
                   |
Observed result + exact input/output hashes + provenance
                   |
Profile/layout/operation reports -> independent review -> release gate

Fuzz, benchmark, crash and runtime reports remain separate evidence lanes.
```

### Invariants

- Never use the implementation under test as the sole oracle for its own expected bytes or values. A same-core round trip is insufficient. Preserve stable case IDs and published input/expectation revisions; corrections supersede, not overwrite history.
- One INT and one UINT logical type, independent physical width; omit repeated TYPE where approved metadata resolves it; actual byte extents must be recoverable and bounded; preserve NULL, missing, empty, zero, raw identity and opaque optional data where grammar permits.
- COLOR/UUID/GRADIENT are owner-approved design directions, not activated type codes. COLOR candidate 0x0A uses the entire existing LENGTH_WIDTH per-value slot as format selector; actual width from approved descriptor; structural LEN unchanged. UUID candidate 0x0B uses actual LEN=16, RFC octet order. GRADIENT candidate 0x0C uses actual outer LEN and approved typed stop grammar pending decision. No speculative binary fixture approved. RAM layouts never dictate wire encoding; exact format and raw bytes preserved. Old-reader rejection, dynamic/fixed contexts and all IDs require spec review.
- Independent typed equality, exact physical byte identity, canonical representation and visual/numeric equivalence are different assertions. Negative fixture isolates a rule; expected error location only when specified; bounded resource policy separate from validity.
- Check required feature negotiation before unknown framing; no implicit function execution, network resolution, unauthenticated plaintext, unbounded allocation or arbitrary trust in fixture data.
- A scenario definition, review, actual execution, and release qualification are different states. Check a narrow task only with its specified evidence; parent checked only when all descendants checked. A missing adapter/provider, skipped required operation or unsupported feature is not a passing positive result. Expected rejection passes only when the expected error is observed.

## Baseline audit and scope

At the inspected manifest revision: 42 base vectors in 26 Markdown sources; 126 executable scenario definitions and 252 assertion records (221 CLI, 31 adapter, including 26 conditional provider assertions); 9 scenarios have auxiliary inputs. All 42 vectors have review=candidate, and not_tested is empty, which is not proof of complete coverage. Effective scenario counts: StandardDDM 51, SchemaDDM 24, PackedDDM 20, ContainerDDM 10, ImmutableDDM 2, DeltaDDM 4, LazyDDM 1, MappedDDM 1, BlobDDM 13. No scenarios assigned to the other eleven profiles. The Python runner and installed-package C++ adapter exist; repository tree contains no CI workflow or published report file. Core status reports 126 executable scenarios per provider configuration; this inspection does not reproduce that run. Core release/release.json has conformance_report=null. No new test execution, independent review, approval, release or implementation change is claimed here. Older README/roadmap wording that only documentation exists is stale; runnable definitions exist but reviewed release evidence is still missing.

The first reader requirement covers every approved layout of StandardDDM, SchemaDDM and PackedDDM and the owner-approved mixed Container claim. Current core release target also requires independently reviewed evidence for nine existing partially implemented profiles. Eleven advanced profiles and DB/runtime remain separate staged work. Exact scope must be approved in spec; no reader/writer/profile completion inferred from this count.

## 1. Governance, independence and evidence gates

The corpus is a specification-driven oracle, not the reference implementation's test dump. Approval, execution and release are independent dimensions.

### 1.1. Repository scope and authority

Spec decisions and versioned grammar govern bytes. Core engineering requirements guide coverage, not normative allocations. [Core §1.1](https://github.com/YoungLionOrganization/ddm-core/blob/20e4b67577734e02938afcfad33efab263c5ca994a61522524470786c1a24185/ARCHITECTURE.md#L69-L114)

#### 1.1.1. Maintain independent fixture repository and contributor rules

AGENTS.md requires independent expected values, immutable published inputs and spec links; DESIGN.md records worksheet and error policy.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 1.1.2. Separate candidate fixtures from approved vectors

All 42 manifest vectors currently have review=candidate; the runner carries review into each result. This proves labeling only.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 1.1.3. Define reviewed capability matrix for all versions and 20 profiles

For each profile/layout/operation, track candidate, approved, implemented, tested, pass, fail and not-tested separately; no inferred status from presence.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 1.1.4. Establish independent reviewer and approval workflow

Review byte worksheet, spec revision, expected values, single-fault mutation and oracle provenance; prohibit approval based solely on core output.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 1.1.5. Freeze corpus release IDs and supersession policy

Keep old bytes and expectations by immutable case revision, hash and release tag; correction creates a new revision; record impact on old reports.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 1.1.6. Maintain open decisions and cross-repository dependencies

Use docs/OPEN-DECISIONS.md and pinned ddm-spec/core requirements. Unapproved grammar must remain candidate or blocked.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 1.1.7. Enforce scope and release readiness

First reader gate Standard/Schema/Packed plus mixed Container per owner decision; current nine-profile core release requires all nine reviewed results; separate advanced, writer, DB and runtime claims.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 1.2. Traceable roadmap and working protocol

One stable ID per independently verifiable artifact or obligation.

#### 1.2.1. Record baseline manifest, repository and spec revisions

See architecture preamble and inventory. Baseline is an inspection, not a new implementation run.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 1.2.2. Maintain requirement-to-case coverage index

Map every normative rule to candidate/approved case IDs, positive/negative directions, layout, capability and execution status. Report gaps explicitly.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 1.2.3. Automate stale-reference and coverage checks

Check roadmap links, missing IDs, unknown references, stale spec pins and duplicate case IDs in CI; do not require reading full architecture.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 1.2.4. Keep independent atomic commits and evidence history

Each reviewed fixture or runner increment includes its directly relevant tests, manifest update and evidence, never mass-tick placeholders.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

## 2. Fixture corpus and independent oracle

Manifest and fixtures are data. The reference writer may be an implementation under test, never the sole producer of expected results.

### 2.1. Manifest schema and reproducibility

Existing manifest v1 contains source/block/hash/profile/version/layout/authority/review and case assertions. Keep byte-level and logical expectations separate.

#### 2.1.1. Maintain manifest v1 with source, block, hash, scope and review

fixtures/cases.json: 42 vector records, all candidate; 126 scenario IDs, 252 assertion records including conditional alternatives.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 2.1.2. Load Markdown hex blocks and verify SHA-256

tools/run_vectors.py read_vector reads numbered fenced text blocks and checks decoded byte digest; scope of check is source loading.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 2.1.3. Apply checked byte mutations with expected original bytes

mutate verifies offset and before bytes, then applies after bytes; retains original fixture.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 2.1.4. Validate unique scenario IDs and auxiliary input names

load_cases uses regex and rejects duplicate IDs and invalid auxiliary names.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 2.1.5. Define strict versioned manifest schema and reject invalid fields

Validate types, enums, limits, duplicate JSON keys, unknown keys, review authority, exact assertion shape, relative paths and all digests.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 2.1.6. Pin fixture revision and governing specification per case

Current top-level spec_revision and authority reference insufficient for mixed revisions/supersession; verify exact rule and line/section.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 2.1.7. Track independent worksheet/provenance and reviewers

Record source derivation, reviewed bytes, expected logical type/state, error rule, independent author/reviewer and superseded revision.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 2.1.8. Materialize exact complete-file, section and payload scope

Explicit external descriptors, offsets and width context; no section-only case substituted for complete profile dispatch.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 2.1.9. Add generated binary export and immutable artifact hashes

Reproduce exact decoded bytes without relying on Markdown presentation; verify artifact list and package manifest.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 2.1.10. Separate semantic expected values from presentation assertions

Canonical typed JSON or stable schema distinguishes missing/null/empty/zero, arbitrary ints, raw float bits, registries and ordered values; presentation remains separate.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 2.1.11. Review malformed single-fault and multi-fault corpus

Keep positive controls, document mutation and exact expected error; multi-fault precedence only when spec defines it.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 2.1.12. Maintain candidate/approved/deferred/unexecuted inventory

Every expected required capability appears even if no vector is runnable; avoid empty not_tested list implying complete scope.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 2.2. Oracle tooling and corpus self-tests

Independently derive all framing and semantic expectations without core algorithms.

#### 2.2.1. Check exact writer output against independently pinned input mutations

runner check handles output_mutations, expected bytes and first differing byte; manifest contains writer scenarios.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 2.2.2. Verify authenticated writer output with independent AESGCM provider

verify_authenticated_stream uses Python cryptography, not core; conditional availability is separate from approval.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 2.2.3. Build independent byte worksheet/reference oracle

Use bounded Python struct/int/decimal/reference code and reviewed literal vectors; no importing core implementation or copying its output as oracle.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 2.2.4. Add corpus lint and self-test without installed core

Validate every base/aux digest, before-mutation, IDs, schema, conditional branches, placeholders and authority; test corrupt manifest fixtures.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 2.2.5. Add independent canonical and exact numeric oracle

Separate raw typed equality from logical canonical equality; prove arbitrary width, decimal, NaN policy, references and custom namespaces.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 2.2.6. Generate metamorphic controls without masking bugs

Independently calculate expected invariant for metadata-width migration, equivalent layouts, permutation, truncation and round trips; same-core round trip alone is insufficient.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 2.2.7. Publish minimized regressions with reproducible seeds

Record generator/seed, exact inputs, independent expectation and affected requirements; no production secrets.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 2.2.8. Validate profile/layout coverage completeness mechanically

Cross-reference declared required layouts against case records and reviewed rules; all missing or skipped required cases remain open.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

## 3. Runner, adapters and result contracts

Existing Python runner and installed public C++ adapter form the initial harness; isolate test infrastructure errors from conformance failures.

### 3.1. Runner execution and observed assertions

tools/run_vectors.py load_cases, check, run_case and main.

#### 3.1.1. Run CLI and adapter assertions in isolated per-case directories

TemporaryDirectory and per-case input/output files; explicit argv, subprocess timeout, no shell.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 3.1.2. Capture actual exit, stdout and stderr separately

check records expected/observed and distinguishes unexpected process exits and errors.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 3.1.3. Check error category, exact output and absent output

DIAGNOSTIC category extraction, exact output bytes, output_absent and first differing byte implemented.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 3.1.4. Select provider-dependent assertion branches

--openssl/--zstd/--lz4/--deflate and when predicates; case without enabled operations becomes ERROR.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 3.1.5. Record unavailable adapter as NOT_TESTED

run_case does not treat missing adapter as PASS.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 3.1.6. Write JSON summary and per-case results

report v1 captures manifest/spec digest, executable hashes, implementation revision argument, providers, platform, invocation and operations.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 3.1.7. Validate provider matrix and report conditional exclusions

Record skipped branch IDs, actual build capability and reason; verify every supported/disabled matrix branch independently.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 3.1.8. Add deterministic case/profile/layout/operation filtering and sharding

Preserve omitted required cases as NOT_TESTED in release scope; no filtered run can masquerade as full run.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 3.1.9. Add limits for subprocess output, time, memory and temporary storage

Configurable bounded execution, process-group cleanup, resource isolation and error reporting; current capture_output is unbounded.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 3.1.10. Harden source/path/output and assertion inputs

Reject path traversal, symlinks/untrusted executable placeholders, malformed mutations, unknown tools/providers; sandbox external parsers.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 3.1.11. Distinguish FAIL, ERROR, SKIP and NOT_TESTED at operation and case level

Expected rejection PASS only if category/status correct; release fail-closed on missing evidence, runner errors or zero executed assertions.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 3.1.12. Expose independent structured typed-result protocol

Machine-readable output separate from CLI wording; preserve exact bytes, types, nested identities, error category and offset when normative.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 3.1.13. Add runner self-tests with mock executables and failing inputs

Test crashes, hangs, missing output, wrong digest, bad conditional branches, invalid report and no adapter; mock tests are not DDM conformance.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 3.1.14. Add deterministic parallel execution and safe report merge

Stable ordering, duplicate case rejection, immutable scope/configuration and output isolation.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 3.2. Public API adapter and implementation-neutral interoperability

tools/adapter uses find_package(DDMCore CONFIG REQUIRED), links DDM::Core.

#### 3.2.1. Build an adapter against installed public package interface

tools/adapter/CMakeLists.txt; no internal source linkage.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 3.2.2. Expose public canonical, mapped, lazy, writer and schema operations

tools/adapter/main.cpp contains actual commands; manifest includes adapter assertions. Not proof all API operations covered.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 3.2.3. Complete structured adapter error mapping

Current error() maps provider_unavailable/key_unavailable/integrity_failure; other codes become unexpected_error. Map all spec-defined categories.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 3.2.4. Define stable neutral adapter protocol and capability handshake

Specify versions, operations, typed expectations, exact byte outputs, resource policy, provider detection and unsupported behavior.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 3.2.5. Support independent non-C++ implementations

Provide reference harness protocol, implementation-specific adapters and cross-language fixture execution; no core linkage required for neutral runner.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 3.2.6. Expand adapter operations for schemas, references, migration, budgets and mutation

Add public API operations and fault/lifetime tests with independent expected results.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 3.2.7. Add adapter coverage for COLOR, UUID and GRADIENT after specification activation

Generic access, bit-exact bytes, conversion policy, packed views and no implicit evaluation; provisional types remain not tested.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 3.2.8. Verify public package build/install across supported platforms

Pin compiler, dependencies, provider flags, ABI/build settings and exact executable hashes; separate package smoke from conformance.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

## 4. Binary primitives, bootstrap and common failure semantics

Cross-profile wire safety prerequisites; common rules from [Core §2](https://github.com/YoungLionOrganization/ddm-core/blob/20e4b67577734e02938afcfad33efab263c5ca994a61522524470786c1a24185/ARCHITECTURE.md#L150-L151).

### 4.1. Checked widths, arithmetic and scalar framing

Use exact independently calculated control bytes at each boundary.

#### 4.1.1. Cover all legal independent metadata widths 1–8 bytes

Include 3/5/6/7, zero, illegal widths, maximum values, overflow and checked narrowing; no implicit native-width assumptions.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 4.1.2. Cover count, stride, offset and extent overflow

Boundary subtraction, multiplication, header+body, nested length, allocation and decompression; tiny malformed controls.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 4.1.3. Cover arbitrary-width integer payload versus metadata limits

One INT/UINT type; signed two's complement, minimal and noncanonical permitted cases, 9/16/large widths; growth 255→256 and signed boundary.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 4.1.4. Cover zero-length, trailing and truncated inputs

Distinguish empty payload, invalid integer, trailing bytes and parent crossing; exact allowed error category.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 4.1.5. Cover metadata width conversion at every recursive context

Compare all IDs, types, ref/offsets, lengths and unknown optional bytes; unsupported remap rejects; existing STD-NEST-WIDTH-GROW is subset.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 4.1.6. Add independent malformed-input fuzz corpus and arithmetic oracle

Reproducible seeds, minimized cases, no unbounded loops or allocations; assert category and unchanged state.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 4.2. Bootstrap, feature negotiation and capability gates

Retain existing 16-byte draft and versioned extensions; open decisions are not implemented allocations.

#### 4.2.1. Cover magic, versions, profile/root combinations and header extent

Positive complete files, wrong magic/version/profile/root, truncated header and independent metadata widths.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 4.2.2. Cover required/optional unknown feature envelope boundaries

Existing feature cases are initial subset; add ordering, repeated/unsupported descriptors, opaque preservation and next-value reads.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 4.2.3. Cover new producer/old reader negotiation for proposed types and profiles

Reject unsupported required type semantics before mis-skipping COLOR; no speculative legacy grammar.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 4.2.4. Cover large header, extended metadata/profile and directory decisions

Blocked on spec; independently test approved future rules, old readers, limits and exact boundaries.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 4.2.5. Verify resource budget and error taxonomy across all profiles

Same valid bytes under low/high policy; malformed versus resource_limit; no successful complete decode after invalid input.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 4.2.6. Cover operation-wide allocation accounting and cancellation

Metadata, registry, nested/index buffers, codec scratch and read counters; adapter observes actual configured bounds.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

## 5. Logical values, registries, schemas and identity

Common semantics and new types; independent assertions preserve exact logical and physical identity where specified. [Core §3](https://github.com/YoungLionOrganization/ddm-core/blob/20e4b67577734e02938afcfad33efab263c5ca994a61522524470786c1a24185/ARCHITECTURE.md#L384-L385); [Core §4](https://github.com/YoungLionOrganization/ddm-core/blob/20e4b67577734e02938afcfad33efab263c5ca994a61522524470786c1a24185/ARCHITECTURE.md#L1148-L1149).

### 5.1. Scalar, compound and canonical value oracle

Existing scalar/nested/map/set/custom vectors are evidence inventory, not completion.

#### 5.1.1. Cover NULL, MISSING, false, zero and empty in all relevant contexts

Presence and validity separate; explicit null/default distinctions; empty records/lists/maps/sets.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 5.1.2. Cover UTF-8 and byte strings comprehensively

Embedded NUL, multibyte byte counts, invalid scalar/overlong/truncated sequences, no silent normalization.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 5.1.3. Cover INT/UINT, DECIMAL and FLOAT exact boundaries

Huge values, signed/unsigned order, coefficient/exponent, rounding, NaN/signed zero/subnormal/infinity per approved policy.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 5.1.4. Cover timestamp/duration units and precision

Epoch, signed range, unsupported unit/layout, exact typed conversion; gate unfrozen formats.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 5.1.5. Cover heterogeneous nested records, lists, tuples, unions, maps and sets

Deep/nested bounds, keys, duplicates, unknown IDs, exact order and type inference; malformed sibling boundaries.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 5.1.6. Cover canonical equality and hash across storage layouts

Physical hash distinct from logical hash; independent bytes, custom namespaces, canonical ordering, map/set duplicates, numeric typed equality.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 5.1.7. Cover custom compound canonical identities and cyclic references

Block unresolved cross-registry identity until spec; preserve sharing, cycles and object identity without recursive expansion.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 5.2. Registry, schema and reference contracts

Independent cases for stable identity, constraints and revision-specific physical layouts.

#### 5.2.1. Cover field and custom type registries, widths and scope

Duplicate/retired IDs, namespaces, registry versions, names, unknown base, alias/inheritance only once approved.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 5.2.2. Cover schema catalog logical/layout revision distinction

Multiple versions, zero records, missing/unknown layout, default values and migration; existing catalog cases are subset.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 5.2.3. Cover schema constraints and lossless migration

Required, nullable, optional, exact type/range, item counts, name/ID remap, overflow and opaque/default preservation.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 5.2.4. Cover stable object identity, relocation and generations

Approved identity grammar, dangling/stale references, shared targets and cycles; no physical pointer assumptions.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 5.2.5. Cover cross-container and external reference boundaries

Explicit resolver, unavailable target, digest/version mismatch, authorization and no implicit network or IO.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 5.2.6. Cover registry/descriptor resource limits and malicious cycles

No unbounded traversal, duplicate identities, conflicting mappings or allocation overflow.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 5.3. COLOR candidate independent conformance

Blocked for wire execution until spec approval. Core design [Core §3.3](https://github.com/YoungLionOrganization/ddm-core/blob/20e4b67577734e02938afcfad33efab263c5ca994a61522524470786c1a24185/ARCHITECTURE.md#L566-L901); [COLOR-DESIGN.md](https://github.com/YoungLionOrganization/ddm-core/blob/20e4b67577734e02938afcfad33efab263c5ca994a61522524470786c1a24185/docs/COLOR-DESIGN.md).

#### 5.3.1. Freeze independent format-ID and descriptor width fixtures

One logical 0x0A candidate, every approved format, bit order, exact zeros, unknown format, accepted padding and context.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 5.3.2. Verify full existing LENGTH_WIDTH slot is format selector only for COLOR

Widths 1/2/3/5/8, selector != actual width, following ordinary field; no added FMT field, unchanged structural lengths.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 5.3.3. Verify dynamic and fixed context negotiation and safe skipping

Bounded unknown cases, legacy reject, descriptor-derived extent, no reinterpretation of structural LEN.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 5.3.4. Verify bit-exact COLOR and context through generic access and re-encoding

Mixed all formats, 256+ descriptors, float raw bits, hidden RGB, NULL/missing, migration and exact output.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 5.3.5. Verify conversion separately with independent color-space oracle

Explicit rounding/gamut/alpha/profile policy, unsupported context fails; no silent conversion on load.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 5.3.6. Verify private memory modes and public API equivalence

Raw/packed/palette/rank/blocks/zero-copy and mutation, independent logical oracle and memory budget; no private metadata on wire.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 5.3.7. Benchmark millions per format and mixed cardinalities separately

Retained/scratch/RSS and p50/p95/p99, exact format preservation; performance not wire conformance.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 5.4. UUID candidate independent conformance

Blocked for activation until spec. [Core §3.4](https://github.com/YoungLionOrganization/ddm-core/blob/20e4b67577734e02938afcfad33efab263c5ca994a61522524470786c1a24185/ARCHITECTURE.md#L902-L1010); [UUID-DESIGN.md](https://github.com/YoungLionOrganization/ddm-core/blob/20e4b67577734e02938afcfad33efab263c5ca994a61522524470786c1a24185/docs/UUID-DESIGN.md).

#### 5.4.1. Freeze RFC 9562 octet order and exact 16-byte LEN vectors

Candidate 0x0B; nil/max, versions and variants, 0/15/17 malformed lengths, metadata width cases; no endian reversal.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 5.4.2. Verify generic/nested/schema/packed/dynamic UUID context and legacy rejection

Actual length 16, wrapper extent includes discriminator, fixed stride only when existing descriptor supports.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 5.4.3. Verify text/GUID adapters and variant/version extraction

Canonical text, invalid text, mixed-endian adapter explicit, unknown layouts and timestamp optionality.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 5.4.4. Verify typed equality/hash/order and MAP/SET keys

16 raw bytes and type, lexicographic canonical order, no implicit BYTES/UINT coercion.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 5.4.5. Verify optional generation and provider-disabled behavior

v4/v7 secure entropy and clock mock, rollback/exhaustion/concurrency, no implicit generation or uniqueness claim.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 5.4.6. Verify packed/prefix/constant-bit/palette modes and benchmarks

Exact 16-byte reconstruction under mixed variants, memory/latency, no extra wire state.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 5.5. GRADIENT candidate independent conformance

Depends on COLOR and numeric rules; [Core §3.5](https://github.com/YoungLionOrganization/ddm-core/blob/20e4b67577734e02938afcfad33efab263c5ca994a61522524470786c1a24185/ARCHITECTURE.md#L1011-L1147); [GRADIENT-DESIGN.md](https://github.com/YoungLionOrganization/ddm-core/blob/20e4b67577734e02938afcfad33efab263c5ca994a61522524470786c1a24185/docs/GRADIENT-DESIGN.md).

#### 5.5.1. Freeze candidate type and existing tuple/list body grammar

Candidate 0x0C, outer real LEN, eight-item proposal pending, typed child COLOR selector and enclosing actual lengths.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 5.5.2. Verify all approved geometry, coordinate and spread modes

RAMP/LINEAR/RADIAL/CONIC, PAD/REPEAT/REFLECT, negative/domain, degeneracy and explicit context.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 5.5.3. Verify exact ordered positions, duplicates, hints and source colors

Typed numeric precision, duplicate hard stops, signed zero, mixed format/context, malformed counts/order/NaN positions.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 5.5.4. Verify independent analytical evaluation oracle

Endpoints, hard edges, wrap/reflect, alpha/hue/space, midpoint hints, radial/conic; explicit tolerances and output policy, no auto evaluation.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 5.5.5. Verify generic access, migration and exact structural/canonical identity

All existing applicable contexts, width changes, legacy gate and no approximate key/dedup.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 5.5.6. Verify flat arenas/shared ramps and bounded cache

Fixed/variable stop counts, exact position/COLOR storage, COW lifetime, no LUT substituted for source; benchmark separately.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

## 6. StandardDDM profile coverage

Core [Core §6](https://github.com/YoungLionOrganization/ddm-core/blob/20e4b67577734e02938afcfad33efab263c5ca994a61522524470786c1a24185/ARCHITECTURE.md#L1753-L1754). Existing inventory in section 16 supplies candidate scenario definitions; do not mark comprehensive profile coverage checked.

### 6.1. Field roots, list roots and mixed framing

Use complete files and independent typed values.

#### 6.1.1. Complete field registry and repeated TYPE omission cases

Registered fields, unknown/duplicate ID, name UTF-8, missing value, exact end and large widths.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 6.1.2. Complete heterogeneous and homogeneous variable/fixed list coverage

Empty/zero count, mixed scalar types, nonnative widths, following element, bounds and random access.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 6.1.3. Complete offset-indexed nullable sequences

Monotonic offsets, empty/null/missing, exact terminal offset, out-of-range and bitmap padding.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 6.1.4. Complete block-adaptive and shared-schema list cases

Different widths, zero/incorrect counts, schema revision/unknown descriptor, block boundaries, index/full scan equality.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 6.1.5. Complete mixed-root and nested compound coverage

Field/list section boundaries, empty section, overlaps, unknown optional, nested type/registry context.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 6.1.6. Complete dynamic/opaque, registry and feature preservation

Known/unknown discriminator, malformed wrapper, required/optional negotiation, exact preservation through conversion.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 6.1.7. Cover mutable field/list operations, growth and streaming writer

Insert/delete/replace paths, atomic rollback, metadata growth, lossless preservation, independent writer oracle.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 6.1.8. Approve StandardDDM layout and operation matrix

All claimed versions/layouts, reader/writer separate, positive/negative reviewed case IDs and actual reports.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

## 7. SchemaDDM profile coverage

Core [Core §7](https://github.com/YoungLionOrganization/ddm-core/blob/20e4b67577734e02938afcfad33efab263c5ca994a61522524470786c1a24185/ARCHITECTURE.md#L1941-L1942); schema catalog and logical revision distinct.

### 7.1. Physical record layouts and evolution

Complete independent schema and record boundaries.

#### 7.1.1. Complete fixed-width and inline variable record coverage

Adjacent records, schema offsets, invalid lengths/stride, exact random record access.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 7.1.2. Complete fixed-prefix offset-tail and offset-indexed layouts

Offsets origin, monotonicity, empty values, bounds, overlapping/gaps, exact record tail.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 7.1.3. Complete nullable/optional/default presence and validity cases

Absent, null, present empty, default materialization separate; invalid bitmap/padding and required missing.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 7.1.4. Complete capacity slot and overflow reference layouts

At/above capacity, kind/length consistency, padding, gaps, targets, resource budgets.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 7.1.5. Complete hybrid and dynamic schema layouts

Presence + capacity + dynamic types, unsupported discriminator, nested extent, independent zero-record descriptors.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 7.1.6. Complete logical and physical schema revision/cross-layout migration

Stable field IDs, compatible/incompatible revisions, default/opaque retention, reference remap.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 7.1.7. Cover schema catalog constraints and mixed physical layouts

Schema catalog exact writer and read, unknown policy, layout revision, multiple catalogs, future pending spec.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 7.1.8. Approve SchemaDDM complete reader and writer matrix

Per physical layout, version and operation, reviewed independent positive and negative results.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

## 8. PackedDDM profile coverage

Core [Core §8](https://github.com/YoungLionOrganization/ddm-core/blob/20e4b67577734e02938afcfad33efab263c5ca994a61522524470786c1a24185/ARCHITECTURE.md#L2021-L2022); fixed-width and adaptive encodings remain logically typed.

### 8.1. Packed sequences, records and encodings

Independent element and byte-level oracles.

#### 8.1.1. Complete fixed and variable width sequences

Count zero/exact end, nonnative widths, count*stride overflow, fixed/variable type admission.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 8.1.2. Complete block-adaptive lists and fixed record arrays

Random index across block widths, stride/record descriptor bounds, malformed counts.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 8.1.3. Complete RLE and dictionary encodings

Repeat total, zero run, duplicate dictionary/invalid index, order and exact typed values.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 8.1.4. Complete bit packing across arbitrary approved widths

Signed/unsigned, bit order/padding, crossing words, >64 bits after approval, resource cap.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 8.1.5. Cover frame-of-reference, delta and width-table encoding

Blocked until reviewed grammar; independent base arithmetic, overflows, reset and lookup.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 8.1.6. Cover optimizer lossless repack, selection and fallback

Compare exact typed oracle, count cost/metadata, no lossy conversion, independent writer bytes.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 8.1.7. Approve PackedDDM layout and operation coverage

Reader/writer, index, mutation and optimizer separate; all required layouts and negative cases reviewed.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

## 9. ContainerDDM profile coverage

Core [Core §9](https://github.com/YoungLionOrganization/ddm-core/blob/20e4b67577734e02938afcfad33efab263c5ca994a61522524470786c1a24185/ARCHITECTURE.md#L2120-L2121); mixed first-reader claim and independent composition.

### 9.1. Mixed profile directory and section boundaries

Independent child grammar and container contract.

#### 9.1.1. Complete Standard/Schema/Packed mixed file matrix

All three required children, local widths/registries, cross-section references and per-child expected values.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 9.1.2. Cover directory range, order, gaps, duplicate IDs and unsupported required children

Exact bounds, overlaps, invalid child, unknown optional opaque bytes and following section.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 9.1.3. Cover child-local width/schema/registry overrides and identity

Resolve scopes independently; no leaking parent assumptions, relocation after rewrite.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 9.1.4. Cover encrypted/compressed/opaque section combinations

Authentication before plaintext, provider disabled, corrupted directory/context and bounded decompression.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 9.1.5. Cover insert/replace/remove/reorder and writer exact bytes

Preserve unrelated opaque payloads and IDs, reference validation, atomic failure.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 9.1.6. Approve ContainerDDM mixed and transform scope

Review candidate vectors and actual results by child/operation/provider; do not infer full core coverage from directory test.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

## 10. Storage and access profiles

Core [Core §10](https://github.com/YoungLionOrganization/ddm-core/blob/20e4b67577734e02938afcfad33efab263c5ca994a61522524470786c1a24185/ARCHITECTURE.md#L2175-L2176). Each of the five profiles requires independent scope and evidence.

### 10.1. ImmutableDDM — snapshots and block identity

Core [Core §10.1](https://github.com/YoungLionOrganization/ddm-core/blob/20e4b67577734e02938afcfad33efab263c5ca994a61522524470786c1a24185/ARCHITECTURE.md#L2177-L2280)

#### 10.1.1. Complete block manifest, SHA-256 identity and Merkle verification

Pinned independent block bytes, corrupt/missing block, duplicate/reuse, order and exact restore.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 10.1.2. Cover streaming capture and restore with budgets

Bounded transfer, cancellation, source change and failed publication, exact bytes.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 10.1.3. Cover snapshot naming, catalog, retention, pins and GC

Blocked on approved persistent grammar; reachability, concurrent pins, interrupted publication, no deletion of live blocks.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 10.1.4. Approve immutable scope and separate crash evidence

Reviewed reports for applicable operations and layouts; no catalog/recovery claim without tests.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 10.2. DeltaDDM — physical and semantic revisions

Core [Core §10.2](https://github.com/YoungLionOrganization/ddm-core/blob/20e4b67577734e02938afcfad33efab263c5ca994a61522524470786c1a24185/ARCHITECTURE.md#L2281-L2420)

#### 10.2.1. Complete physical edit framing and exact application

Base/target digest, insert/remove/replace, invalid ranges, chains, target validation and source unchanged.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 10.2.2. Cover streamed generation/application and compaction

Large inputs, sparse changes, exact output, bounded scratch, cancellation and publication failure.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 10.2.3. Cover persistent semantic patch paths and guards

Pending grammar, nested set/remove/add/subtract, conflict, stable IDs, atomic rollback.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 10.2.4. Cover delta catalogs, snapshot chain identity and compatibility

Version/pin/retention, corruption, replay and unsupported required features.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 10.2.5. Approve DeltaDDM claim by physical/semantic operation

Independent oracle and actual reports; no semantic grammar claim from root field mutation.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 10.3. LazyDDM — bounded access

Core [Core §10.3](https://github.com/YoungLionOrganization/ddm-core/blob/20e4b67577734e02938afcfad33efab263c5ca994a61522524470786c1a24185/ARCHITECTURE.md#L2421-L2504)

#### 10.3.1. Complete independent lazy lookup and full-validation distinction

Read known early value before later malformed value, validate_all detects error; exact same typed value.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 10.3.2. Cover cache budgets, hits, eviction, prefetch and read metrics

Instrument source, requested versus actual bytes, bounds and cancellation; provider behavior separately.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 10.3.3. Cover section cache, streaming iterators and reference resolution

Nested sections and lazy malformed data, no implicit external IO; resource and lifetime.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 10.3.4. Approve lazy access scope with observed metrics

Do not claim latency/memory performance from mere success.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 10.4. MappedDDM — backing lifetime

Core [Core §10.4](https://github.com/YoungLionOrganization/ddm-core/blob/20e4b67577734e02938afcfad33efab263c5ca994a61522524470786c1a24185/ARCHITECTURE.md#L2505-L2569)

#### 10.4.1. Complete retained mapped view lifetime matrix

Reader destroyed, slice/nested view, close/ownership, mapping disabled fallback.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 10.4.2. Cover writable private snapshots, resize and staged publication

Old views unchanged, failed mutation rollback, file replacement and platform mapping behavior.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 10.4.3. Cover offset/alignment, mapping failures and resource limits

Empty/range/large mapping, unaligned payload, source mutation and truncation policy; no unsafe platform assumptions.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 10.4.4. Approve mapped scope and separate OS-dependent evidence

Report mapping capability, provider/OS settings and exact public API observations.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 10.5. BlobDDM — ranges, codecs and authenticated chunks

Core [Core §10.5](https://github.com/YoungLionOrganization/ddm-core/blob/20e4b67577734e02938afcfad33efab263c5ca994a61522524470786c1a24185/ARCHITECTURE.md#L2570-L2710)

#### 10.5.1. Complete raw chunk directory and logical-range access

Cross-boundary, zero/exact-end ranges, count/length/CRC, corrupted/overlap and invalid offset. See [candidate probes](docs/DDM-03.md).

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 10.5.2. Complete Zstd/LZ4/DEFLATE provider matrix and expansion caps

Known independent compressed bytes, disabled provider, corrupt/trailing/oversized output and bounded range. See [candidate probes](docs/DDM-03.md).

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 10.5.3. Complete authenticated chunk identity, placement and writer verification

Independent AES-GCM, wrong key/tag/AAD/nonce/placement, nonseekable and provider unavailable, no unauthenticated plaintext. See [candidate probes](docs/DDM-03.md).

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 10.5.4. Cover partial mutation, rechunking, encrypted reuse and key rotation

Pending decisions; exact retained bytes, fresh nonce rules, invalid reuse rejection and atomic output.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 10.5.5. Approve BlobDDM per codec/auth/mutation scope

Report provider configuration and exact range results; no partial-write or key rotation claim without evidence.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

## 11. Advanced profile conformance — eleven future profiles

No manifest scenarios currently assigned to these profiles. All remain blocked by approved versioned grammar and reviewed fixtures. No candidate design example is an approved binary vector.

### 11.1. RowPageDDM — independent future coverage

[Core §11.1](https://github.com/YoungLionOrganization/ddm-core/blob/20e4b67577734e02938afcfad33efab263c5ca994a61522524470786c1a24185/ARCHITECTURE.md#L2713-L2766). Do not assign codes or create approved vectors before ddm-spec.

#### 11.1.1. Approve versioned RowPageDDM grammar and independent worksheet

page/slot/generation/overflow; layout IDs, metadata widths, offset origin, version and compatibility.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 11.1.2. Create complete-file positive reader and indexed access vectors

Insert/delete/relocate, generation, free-space/overlap and torn-page recovery; independent logical values and exact file bytes.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 11.1.3. Create isolated negative, boundary and resource vectors

slotted page exact bounds, record identity and checked compaction; tiny single-fault controls and exact category.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 11.1.4. Create writer, conversion and mutation evidence where approved

Exact independent bytes or typed semantics; rollback, migration and unknown optional preservation.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 11.1.5. Publish reviewed profile-specific compatibility and execution report

Pin corpus/spec/implementation and required capabilities; missing evidence stays open.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 11.2. ColumnarDDM — independent future coverage

[Core §11.2](https://github.com/YoungLionOrganization/ddm-core/blob/20e4b67577734e02938afcfad33efab263c5ca994a61522524470786c1a24185/ARCHITECTURE.md#L2767-L2862). Do not assign codes or create approved vectors before ddm-spec.

#### 11.2.1. Approve versioned ColumnarDDM grammar and independent worksheet

row-group and column descriptor; layout IDs, metadata widths, offset origin, version and compatibility.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 11.2.2. Create complete-file positive reader and indexed access vectors

fixed/offset/dictionary/nullable/nested columns, projection and row groups; independent logical values and exact file bytes.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 11.2.3. Create isolated negative, boundary and resource vectors

offset/validity, predicate statistics and late materialization; tiny single-fault controls and exact category.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 11.2.4. Create writer, conversion and mutation evidence where approved

Exact independent bytes or typed semantics; rollback, migration and unknown optional preservation.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 11.2.5. Publish reviewed profile-specific compatibility and execution report

Pin corpus/spec/implementation and required capabilities; missing evidence stays open.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 11.3. KeyValueDDM — independent future coverage

[Core §11.3](https://github.com/YoungLionOrganization/ddm-core/blob/20e4b67577734e02938afcfad33efab263c5ca994a61522524470786c1a24185/ARCHITECTURE.md#L2863-L2910). Do not assign codes or create approved vectors before ddm-spec.

#### 11.3.1. Approve versioned KeyValueDDM grammar and independent worksheet

typed key/value and tombstone; layout IDs, metadata widths, offset origin, version and compatibility.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 11.3.2. Create complete-file positive reader and indexed access vectors

key comparison/hash/collision, lookup, insert/delete and namespace; independent logical values and exact file bytes.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 11.3.3. Create isolated negative, boundary and resource vectors

canonical key identity, tombstones and index bounds; tiny single-fault controls and exact category.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 11.3.4. Create writer, conversion and mutation evidence where approved

Exact independent bytes or typed semantics; rollback, migration and unknown optional preservation.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 11.3.5. Publish reviewed profile-specific compatibility and execution report

Pin corpus/spec/implementation and required capabilities; missing evidence stays open.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 11.4. IndexDDM — independent future coverage

[Core §11.4](https://github.com/YoungLionOrganization/ddm-core/blob/20e4b67577734e02938afcfad33efab263c5ca994a61522524470786c1a24185/ARCHITECTURE.md#L2911-L2958). Do not assign codes or create approved vectors before ddm-spec.

#### 11.4.1. Approve versioned IndexDDM grammar and independent worksheet

tree/hash index and target identity; layout IDs, metadata widths, offset origin, version and compatibility.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 11.4.2. Create complete-file positive reader and indexed access vectors

search/range, bucket/node corruption, stale generation, duplicates; independent logical values and exact file bytes.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 11.4.3. Create isolated negative, boundary and resource vectors

ordering, pointer/offset bounds, collisions and rebuild; tiny single-fault controls and exact category.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 11.4.4. Create writer, conversion and mutation evidence where approved

Exact independent bytes or typed semantics; rollback, migration and unknown optional preservation.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 11.4.5. Publish reviewed profile-specific compatibility and execution report

Pin corpus/spec/implementation and required capabilities; missing evidence stays open.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 11.5. SortedRunDDM — independent future coverage

[Core §11.5](https://github.com/YoungLionOrganization/ddm-core/blob/20e4b67577734e02938afcfad33efab263c5ca994a61522524470786c1a24185/ARCHITECTURE.md#L2959-L3006). Do not assign codes or create approved vectors before ddm-spec.

#### 11.5.1. Approve versioned SortedRunDDM grammar and independent worksheet

run/block/restart directory; layout IDs, metadata widths, offset origin, version and compatibility.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 11.5.2. Create complete-file positive reader and indexed access vectors

sorted range, merge, tombstones and restart keys; independent logical values and exact file bytes.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 11.5.3. Create isolated negative, boundary and resource vectors

order/duplicate policy, corrupt restart and index offsets; tiny single-fault controls and exact category.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 11.5.4. Create writer, conversion and mutation evidence where approved

Exact independent bytes or typed semantics; rollback, migration and unknown optional preservation.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 11.5.5. Publish reviewed profile-specific compatibility and execution report

Pin corpus/spec/implementation and required capabilities; missing evidence stays open.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 11.6. JournalDDM — independent future coverage

[Core §11.6](https://github.com/YoungLionOrganization/ddm-core/blob/20e4b67577734e02938afcfad33efab263c5ca994a61522524470786c1a24185/ARCHITECTURE.md#L3007-L3054). Do not assign codes or create approved vectors before ddm-spec.

#### 11.6.1. Approve versioned JournalDDM grammar and independent worksheet

append record/sequence/checksum; layout IDs, metadata widths, offset origin, version and compatibility.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 11.6.2. Create complete-file positive reader and indexed access vectors

committed prefix, torn record, replay and recovery mode; independent logical values and exact file bytes.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 11.6.3. Create isolated negative, boundary and resource vectors

valid committed prefix, corrupt checksum, sequence and truncation; tiny single-fault controls and exact category.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 11.6.4. Create writer, conversion and mutation evidence where approved

Exact independent bytes or typed semantics; rollback, migration and unknown optional preservation.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 11.6.5. Publish reviewed profile-specific compatibility and execution report

Pin corpus/spec/implementation and required capabilities; missing evidence stays open.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 11.7. EventDDM — independent future coverage

[Core §11.7](https://github.com/YoungLionOrganization/ddm-core/blob/20e4b67577734e02938afcfad33efab263c5ca994a61522524470786c1a24185/ARCHITECTURE.md#L3055-L3102). Do not assign codes or create approved vectors before ddm-spec.

#### 11.7.1. Approve versioned EventDDM grammar and independent worksheet

event identity/order/timestamp; layout IDs, metadata widths, offset origin, version and compatibility.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 11.7.2. Create complete-file positive reader and indexed access vectors

stream append, replay, duplicate/late event policy; independent logical values and exact file bytes.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 11.7.3. Create isolated negative, boundary and resource vectors

sequence/order, exact time and independent event identity; tiny single-fault controls and exact category.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 11.7.4. Create writer, conversion and mutation evidence where approved

Exact independent bytes or typed semantics; rollback, migration and unknown optional preservation.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 11.7.5. Publish reviewed profile-specific compatibility and execution report

Pin corpus/spec/implementation and required capabilities; missing evidence stays open.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 11.8. GraphDDM — independent future coverage

[Core §11.8](https://github.com/YoungLionOrganization/ddm-core/blob/20e4b67577734e02938afcfad33efab263c5ca994a61522524470786c1a24185/ARCHITECTURE.md#L3103-L3150). Do not assign codes or create approved vectors before ddm-spec.

#### 11.8.1. Approve versioned GraphDDM grammar and independent worksheet

vertex/edge/adjacency; layout IDs, metadata widths, offset origin, version and compatibility.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 11.8.2. Create complete-file positive reader and indexed access vectors

cycles, sharing, dangling edges, directedness and properties; independent logical values and exact file bytes.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 11.8.3. Create isolated negative, boundary and resource vectors

stable IDs, adjacency bounds and cycle-safe oracle; tiny single-fault controls and exact category.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 11.8.4. Create writer, conversion and mutation evidence where approved

Exact independent bytes or typed semantics; rollback, migration and unknown optional preservation.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 11.8.5. Publish reviewed profile-specific compatibility and execution report

Pin corpus/spec/implementation and required capabilities; missing evidence stays open.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 11.9. SparseDDM — independent future coverage

[Core §11.9](https://github.com/YoungLionOrganization/ddm-core/blob/20e4b67577734e02938afcfad33efab263c5ca994a61522524470786c1a24185/ARCHITECTURE.md#L3151-L3198). Do not assign codes or create approved vectors before ddm-spec.

#### 11.9.1. Approve versioned SparseDDM grammar and independent worksheet

shape/coordinate/index/default; layout IDs, metadata widths, offset origin, version and compatibility.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 11.9.2. Create complete-file positive reader and indexed access vectors

sparse lookup, duplicates, implicit default, dense equivalence; independent logical values and exact file bytes.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 11.9.3. Create isolated negative, boundary and resource vectors

shape overflow, coordinate order and null/default distinction; tiny single-fault controls and exact category.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 11.9.4. Create writer, conversion and mutation evidence where approved

Exact independent bytes or typed semantics; rollback, migration and unknown optional preservation.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 11.9.5. Publish reviewed profile-specific compatibility and execution report

Pin corpus/spec/implementation and required capabilities; missing evidence stays open.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 11.10. TimeSeriesDDM — independent future coverage

[Core §11.10](https://github.com/YoungLionOrganization/ddm-core/blob/20e4b67577734e02938afcfad33efab263c5ca994a61522524470786c1a24185/ARCHITECTURE.md#L3199-L3246). Do not assign codes or create approved vectors before ddm-spec.

#### 11.10.1. Approve versioned TimeSeriesDDM grammar and independent worksheet

time base/sample/delta; layout IDs, metadata widths, offset origin, version and compatibility.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 11.10.2. Create complete-file positive reader and indexed access vectors

window/range, late samples, restart and precision; independent logical values and exact file bytes.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 11.10.3. Create isolated negative, boundary and resource vectors

timestamp order, range/overflow and exact value recovery; tiny single-fault controls and exact category.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 11.10.4. Create writer, conversion and mutation evidence where approved

Exact independent bytes or typed semantics; rollback, migration and unknown optional preservation.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 11.10.5. Publish reviewed profile-specific compatibility and execution report

Pin corpus/spec/implementation and required capabilities; missing evidence stays open.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 11.11. TensorDDM — independent future coverage

[Core §11.11](https://github.com/YoungLionOrganization/ddm-core/blob/20e4b67577734e02938afcfad33efab263c5ca994a61522524470786c1a24185/ARCHITECTURE.md#L3247-L3295). Do not assign codes or create approved vectors before ddm-spec.

#### 11.11.1. Approve versioned TensorDDM grammar and independent worksheet

shape/order/stride/tile; layout IDs, metadata widths, offset origin, version and compatibility.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 11.11.2. Create complete-file positive reader and indexed access vectors

dense/sparse, slicing, projection and nullability; independent logical values and exact file bytes.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 11.11.3. Create isolated negative, boundary and resource vectors

shape product, stride, tile bounds and typed element equality; tiny single-fault controls and exact category.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 11.11.4. Create writer, conversion and mutation evidence where approved

Exact independent bytes or typed semantics; rollback, migration and unknown optional preservation.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 11.11.5. Publish reviewed profile-specific compatibility and execution report

Pin corpus/spec/implementation and required capabilities; missing evidence stays open.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

## 12. Security, resource policy and safe publication

Core [Core §12](https://github.com/YoungLionOrganization/ddm-core/blob/20e4b67577734e02938afcfad33efab263c5ca994a61522524470786c1a24185/ARCHITECTURE.md#L3296-L3297) and common operation context.

### 12.1. Transforms, integrity and trust

Separate format correctness from provider and threat policy.

#### 12.1.1. Cover transform composition and stored/logical lengths

Codec order, unknown required transform, expansion budget, count/offset mismatch, opaque optional only when safe.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 12.1.2. Cover cryptographic authentication and AAD binding

Independent vectors, wrong key/tag/metadata/reorder/replay, no plaintext before auth, nonce policy; no key material in reports.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 12.1.3. Cover integrity and future signatures

CRC vs hash vs authentication; pending signature scope/trust/algorithm decision; exact covered bytes and wrong signer.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 12.1.4. Cover malicious input, denial-of-service and parser fault cases

Recursive limits, allocation, integer overflow, decompression bombs with bounded fixtures, cancellation and process isolation.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 12.1.5. Cover provider disabled and unsupported vs invalid distinctions

No false PASS from skipped operation; record actual provider availability, error categories and safe fallback.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 12.2. Atomic output, crash/fault and recovery tests

Separate independent persistence experiments from logical read vectors.

#### 12.2.1. Cover stage-write failures and unchanged prior output

Disk full, write error, validation failure, temporary cleanup, publication race.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 12.2.2. Cover sync/rename/directory-sync boundaries and platform semantics

Distinguish before/after publication failure, crash injection, prior/new state and durability promises.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 12.2.3. Cover concurrent readers, immutable views and atomic revision publication

Old reader snapshot and new reader valid view, cancellation/rollback; explicit OS/filesystem constraints.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 12.2.4. Publish independent fault-injection reports with exact boundaries

Record filesystem, OS, injection point, durability policy, state oracle and repro invocation; no ordinary PASS as crash evidence.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

## 13. Compatibility, tools and interoperable writers

Core [Core §13](https://github.com/YoungLionOrganization/ddm-core/blob/20e4b67577734e02938afcfad33efab263c5ca994a61522524470786c1a24185/ARCHITECTURE.md#L3467-L3468); producer/reader matrix is separate from single implementation checks.

### 13.1. Compatibility matrix and preservation

Pin versions, layout revisions and actual independent producer/reader builds.

#### 13.1.1. Cover old producer/new reader and new producer/old reader

Exact producer bytes, supported capabilities, expected rejection vs success; preserve old fixtures.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 13.1.2. Cover schema and metadata width migration across versions

Stable identities, old layout, exact unknown optional retention, incompatible required revisions.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 13.1.3. Cover cross-profile conversion and semantic equivalence

Independent logical oracle and exact canonical expectation, no core-only round trip proof.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 13.1.4. Cover unknown optional feature/type opaque preservation

Only approved safely bounded grammar; next known value readable and exact opaque bytes on reencode.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 13.1.5. Publish writer scope and downgrade rules

Approved canonical vs semantic equivalence, unsupported conversion explicit, versioned matrix with missing evidence.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 13.2. Analyzer, validator and public API contracts

Structured results and logical oracle separate from display text.

#### 13.2.1. Verify analyzer counts, widths and effective descriptors

Independent calculation of bytes, root kind, profile, schema, metadata and logical values.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 13.2.2. Verify on-demand versus full validation and precise error policy

Do not promise all content valid after partial lookup; assert offsets only when specified.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 13.2.3. Verify generic field, element, nested, record and traversal APIs

Normal null/missing, exact bytes, type info, references, error and ownership; proposed types gated.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 13.2.4. Verify CLI output, exit codes, repacking and writer operations

Keep presentation tests separate from semantic conformance; independent bytes and rollback.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 13.2.5. Verify schema/index/key operations and optional language adapters

Explicit type identity and boundary behavior; no provider or native ABI assumption.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

## 14. Test execution, performance and release reports

Core [Core §14](https://github.com/YoungLionOrganization/ddm-core/blob/20e4b67577734e02938afcfad33efab263c5ca994a61522524470786c1a24185/ARCHITECTURE.md#L3652-L3653). Current core release manifest has conformance_report=null at inspected revision.

### 14.1. Independent corpus release and reproducible reports

Required release gate must be fail-closed.

#### 14.1.1. Publish reviewed corpus release and spec pin

Immutable manifest plus binary/worksheet hashes, approvals and supersession; current all 42 candidate.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 14.1.2. Upgrade report provenance and per-profile counts

Corpus revision, manifest digest, spec revision, core/adapter exact commits/hashes, compiler, platform, build flags, limits, provider matrix, invocation/reviewer.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 14.1.3. Record all required cases and actual operation outcomes

PASS/FAIL/ERROR/NOT_TESTED/skipped, candidate vs approved, provider exclusions and profile/layout/operation totals; no aggregate-only pass.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 14.1.4. Validate report schema and release gate fail-closed

Reject missing/duplicate/unknown required cases, unapproved fixture, incorrect pin, missing adapter/config, stale hashes and unexpected failures.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 14.1.5. Run approved corpus across nine current profiles and provider configurations

Separate core build/CI from reviewed independent results; no release claim before evidence.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 14.1.6. Publish first three-profile reader and mixed Container results

Owner-required Standard/Schema/Packed layouts and mixed case; profile-specific results and unresolved gaps.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 14.1.7. Publish current nine-profile release evidence for core v0.1.0

Reviewed pinned report link, scope, compiler/provider, exact case IDs; coordinate core release manifest only after authorization.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 14.1.8. Add CI for corpus lint, runner self-tests, pinned adapter and matrix

No workflow exists at baseline; publish artifacts, retain logs, separate candidate runs and approval.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 14.1.9. Build release evidence reproducibility and independent rerun procedure

Pin release/corpus/core/spec and platform; reproducible invocation and review; compare actual output changes.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 14.2. Performance, fuzzing and fault evidence

Benchmarks are not conformance status.

#### 14.2.1. Define workload manifests, seeds, units and baselines

Payload/retained/peak/scratch/RSS, throughput, p50/p95/p99 and configuration; independent reference values.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 14.2.2. Benchmark shared binary, profile and access workloads

1M/10M/100M values, random/sequential, arbitrary widths, large blobs and mixed layouts, provider costs.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 14.2.3. Benchmark COLOR/UUID/GRADIENT private memory and access

Proposed types only after implementation; exact oracle and public API, mixed formats, shared ramps and bounds.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 14.2.4. Retain minimized fuzz regressions and separate sanitizer reports

ASan/UBSan, platform variants, coverage/seed and failure classification; no fake execution.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 14.2.5. Publish performance and fault reports independently of release conformance

Environment, measurement method, limits, error bars or repetitions, no speed claim from theory.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

## 15. Database and explicit runtime boundaries

Core [Core §15](https://github.com/YoungLionOrganization/ddm-core/blob/20e4b67577734e02938afcfad33efab263c5ca994a61522524470786c1a24185/ARCHITECTURE.md#L3883-L3884). No database/runtime implementation in this corpus; future evidence separate from binary reader acceptance.

### 15.1. Function metadata and explicit execution boundary

Inert function descriptors; do not automatically execute code.

#### 15.1.1. Cover approved function/reference metadata grammar

Signatures, closures, dependency identity and unsupported features; opening/validation inert.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 15.1.2. Cover explicit verifier/runtime policies separately

Instruction limits, capabilities, no implicit network/file execution and deterministic failure; pending runtime specification.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 15.1.3. Publish runtime test reports independently

Pin verifier/runtime, budget and sandbox policy; no inference from DDM reader tests.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 15.2. Database transaction, concurrency and recovery contracts

Only after database-specific design and durability decisions.

#### 15.2.1. Cover page/index/key semantics and independent query oracle

Exact typed keys, order, scan/predicate and identity after migration.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 15.2.2. Cover WAL/recovery, durability and crash injection

Approved transaction policy, committed prefix, redo/undo, torn writes and checkpoint boundaries.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 15.2.3. Cover MVCC, concurrent readers/writers and GC

Visibility, snapshot isolation policy, conflicts, pins and version reclamation.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 15.2.4. Publish database-specific reports and scope

Durability policy, OS/filesystem, independent state/query oracle; not a DDM wire release gate.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

## 16. Baseline executable candidate inventory

Exactly the manifest's 42 base vector records (26 source Markdown files), 126 scenario IDs and 252 assertion records. Case count includes provider-conditional assertions and profile overrides. A checked leaf below means only that the manifest defines the scenario, not that its bytes, semantics, approval or execution have been newly verified. Each group remains open for independent approval and observed reports.

### 16.1. StandardDDM 1.0 — field root (standard-field.md block 1)

Source [standard-field.md](fixtures/standard-field.md), block 1; SHA-256 `d54a8ea1de85d91fef4804d33976f8bd24c282dc85f999c29ead806919eafce7`; governing reference `BOOTSTRAP-DRAFT.md#bootstrap-and-standardddm-field-root-candidate`; review `candidate`; 8 scenario(s). Verify independent expectation before approving.

#### 16.1.1. Manifest defines STD-FIELD-001

[fixtures/cases.json:L6](fixtures/cases.json#L6); effective profile StandardDDM; 6 assertion record(s): cli validate → exit 0; cli analyze → exit 0; cli field → exit 0; cli field → exit 0; cli field → exit 0; cli field → exit 3. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.1.2. Manifest defines STD-CANONICAL

[fixtures/cases.json:L15](fixtures/cases.json#L15); effective profile StandardDDM; 1 assertion record(s): adapter canonical-field → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.1.3. Manifest defines MAPPED-LIFETIME

[fixtures/cases.json:L18](fixtures/cases.json#L18); effective profile MappedDDM; 1 assertion record(s): adapter mapped-field → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.1.4. Manifest defines WRITER-INDEPENDENT

[fixtures/cases.json:L21](fixtures/cases.json#L21); effective profile StandardDDM; 1 assertion record(s): adapter write-standard → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.1.5. Manifest defines STD-FIELD-001-TRUNCATED

[fixtures/cases.json:L24](fixtures/cases.json#L24); effective profile StandardDDM; 2 assertion record(s): cli field → exit 0; cli validate → exit 1. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.1.6. Manifest defines STD-FIELD-001-UTF8

[fixtures/cases.json:L29](fixtures/cases.json#L29); effective profile StandardDDM; 2 assertion record(s): cli field → exit 0; cli validate → exit 1. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.1.7. Manifest defines STD-FIELD-001-TRAILING

[fixtures/cases.json:L34](fixtures/cases.json#L34); effective profile StandardDDM; 1 assertion record(s): cli validate → exit 1. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.1.8. Manifest defines STD-FIELD-001-CONVERT

[fixtures/cases.json:L38](fixtures/cases.json#L38); effective profile StandardDDM; 3 assertion record(s): cli convert → exit 0; cli validate → exit 0; cli field → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.1.9. Independently review standard-field.md block 1

Verify SHA-256, decoded bytes, authority at pinned revision, expected values/errors, mutation controls and reviewer; mark approved only after review.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 16.1.10. Execute reviewed standard-field.md block 1 scenarios and publish evidence

Run all applicable assertions under pinned required configurations and adapters; record actual results; no inferred PASS.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 16.2. StandardDDM 1.0 — heterogeneous list (standard-list.md block 1)

Source [standard-list.md](fixtures/standard-list.md), block 1; SHA-256 `9c404f253a84765bdaf4e919f4e7b88603834c09d81305cc59e417e3fed5ffca`; governing reference `BOOTSTRAP-DRAFT.md#standardddm-list-root-candidate`; review `candidate`; 2 scenario(s). Verify independent expectation before approving.

#### 16.2.1. Manifest defines STD-HET-001

[fixtures/cases.json:L47](fixtures/cases.json#L47); effective profile StandardDDM; 4 assertion record(s): cli validate → exit 0; cli element → exit 0; cli element → exit 0; cli element → exit 3. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.2.2. Manifest defines STD-HET-001-TRUNCATED

[fixtures/cases.json:L54](fixtures/cases.json#L54); effective profile StandardDDM; 1 assertion record(s): cli validate → exit 1/truncated_input. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.2.3. Independently review standard-list.md block 1

Verify SHA-256, decoded bytes, authority at pinned revision, expected values/errors, mutation controls and reviewer; mark approved only after review.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 16.2.4. Execute reviewed standard-list.md block 1 scenarios and publish evidence

Run all applicable assertions under pinned required configurations and adapters; record actual results; no inferred PASS.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 16.3. StandardDDM 1.0 — variable-width list (standard-list.md block 2)

Source [standard-list.md](fixtures/standard-list.md), block 2; SHA-256 `f60cad263331ff4931fe3eeb0406cbabe8a423e089c74d26d79600bff512a09d`; governing reference `BOOTSTRAP-DRAFT.md#standardddm-list-root-candidate`; review `candidate`; 2 scenario(s). Verify independent expectation before approving.

#### 16.3.1. Manifest defines STD-VAR-001

[fixtures/cases.json:L61](fixtures/cases.json#L61); effective profile StandardDDM; 4 assertion record(s): cli validate → exit 0; cli element → exit 0; cli element → exit 0; cli element → exit 3. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.3.2. Manifest defines STD-VAR-001-TRUNCATED

[fixtures/cases.json:L68](fixtures/cases.json#L68); effective profile StandardDDM; 1 assertion record(s): cli validate → exit 1/truncated_input. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.3.3. Independently review standard-list.md block 2

Verify SHA-256, decoded bytes, authority at pinned revision, expected values/errors, mutation controls and reviewer; mark approved only after review.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 16.3.4. Execute reviewed standard-list.md block 2 scenarios and publish evidence

Run all applicable assertions under pinned required configurations and adapters; record actual results; no inferred PASS.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 16.4. StandardDDM 1.0 — fixed-width list (standard-list.md block 3)

Source [standard-list.md](fixtures/standard-list.md), block 3; SHA-256 `2abf7beab9c45f01fb3307a9f15324f0a3a9c7092cb197d0488d9ff7db9164d5`; governing reference `BOOTSTRAP-DRAFT.md#standardddm-list-root-candidate`; review `candidate`; 2 scenario(s). Verify independent expectation before approving.

#### 16.4.1. Manifest defines STD-FIX-001

[fixtures/cases.json:L75](fixtures/cases.json#L75); effective profile StandardDDM; 4 assertion record(s): cli validate → exit 0; cli element → exit 0; cli element → exit 0; cli element → exit 3. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.4.2. Manifest defines STD-FIX-001-TRUNCATED

[fixtures/cases.json:L82](fixtures/cases.json#L82); effective profile StandardDDM; 1 assertion record(s): cli validate → exit 1/truncated_input. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.4.3. Independently review standard-list.md block 3

Verify SHA-256, decoded bytes, authority at pinned revision, expected values/errors, mutation controls and reviewer; mark approved only after review.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 16.4.4. Execute reviewed standard-list.md block 3 scenarios and publish evidence

Run all applicable assertions under pinned required configurations and adapters; record actual results; no inferred PASS.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 16.5. StandardDDM 1.1 — feature envelope (feature-envelopes.md block 1)

Source [feature-envelopes.md](fixtures/feature-envelopes.md), block 1; SHA-256 `a0fde668ee3829ea3460daf3097eced4acffcf9a4b8876c3a2dc0a1e3fd8fff9`; governing reference `FORMAT-1.1.md#bootstrap-and-feature-envelopes`; review `candidate`; 6 scenario(s). Verify independent expectation before approving.

#### 16.5.1. Manifest defines STD-FEATURE-OPTIONAL

[fixtures/cases.json:L89](fixtures/cases.json#L89); effective profile StandardDDM; 2 assertion record(s): cli validate → exit 0; cli analyze → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.5.2. Manifest defines STD-FEATURE-OPAQUE-API

[fixtures/cases.json:L94](fixtures/cases.json#L94); effective profile StandardDDM; 2 assertion record(s): adapter feature → exit 0; cli convert → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.5.3. Manifest defines STD-FEATURE-REQUIRED

[fixtures/cases.json:L98](fixtures/cases.json#L98); effective profile StandardDDM; 1 assertion record(s): cli validate → exit 1. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.5.4. Manifest defines STD-FEATURE-BOUNDARY

[fixtures/cases.json:L102](fixtures/cases.json#L102); effective profile StandardDDM; 1 assertion record(s): cli validate → exit 1. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.5.5. Manifest defines STD-FEATURE-LEGACY

[fixtures/cases.json:L106](fixtures/cases.json#L106); effective profile StandardDDM; 1 assertion record(s): cli validate → exit 1/invalid_structure. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.5.6. Manifest defines STD-FEATURE-VERSION

[fixtures/cases.json:L110](fixtures/cases.json#L110); effective profile StandardDDM; 1 assertion record(s): cli validate → exit 1/unsupported_feature. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.5.7. Independently review feature-envelopes.md block 1

Verify SHA-256, decoded bytes, authority at pinned revision, expected values/errors, mutation controls and reviewer; mark approved only after review.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 16.5.8. Execute reviewed feature-envelopes.md block 1 scenarios and publish evidence

Run all applicable assertions under pinned required configurations and adapters; record actual results; no inferred PASS.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 16.6. StandardDDM 1.1 — nested list and tuple (nested-values.md block 1)

Source [nested-values.md](fixtures/nested-values.md), block 1; SHA-256 `6be5dfe6225d492428a4c74dbef48cbea5b71de4d3e0a5968e4920c987b45a78`; governing reference `FORMAT-1.1.md#nested-standardddm-values`; review `candidate`; 2 scenario(s). Verify independent expectation before approving.

#### 16.6.1. Manifest defines STD-NEST-LIST-TUPLE

[fixtures/cases.json:L117](fixtures/cases.json#L117); effective profile StandardDDM; 2 assertion record(s): cli validate → exit 0; cli field → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.6.2. Manifest defines STD-NEST-TUPLE-BOUNDARY

[fixtures/cases.json:L122](fixtures/cases.json#L122); effective profile StandardDDM; 1 assertion record(s): cli validate → exit 1. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.6.3. Independently review nested-values.md block 1

Verify SHA-256, decoded bytes, authority at pinned revision, expected values/errors, mutation controls and reviewer; mark approved only after review.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 16.6.4. Execute reviewed nested-values.md block 1 scenarios and publish evidence

Run all applicable assertions under pinned required configurations and adapters; record actual results; no inferred PASS.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 16.7. StandardDDM 1.1 — nested record and union (nested-values.md block 2)

Source [nested-values.md](fixtures/nested-values.md), block 2; SHA-256 `ee48a84c1d2b9cb88dc81d5e78412b99dc56a4b17a1ac8187f6ffc92d0d3f1fc`; governing reference `FORMAT-1.1.md#nested-standardddm-values`; review `candidate`; 3 scenario(s). Verify independent expectation before approving.

#### 16.7.1. Manifest defines STD-NEST-RECORD-UNION

[fixtures/cases.json:L129](fixtures/cases.json#L129); effective profile StandardDDM; 5 assertion record(s): cli validate → exit 0; cli field → exit 0; cli nested-field → exit 0; cli field → exit 0; cli field → exit 3. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.7.2. Manifest defines STD-NEST-REPLACE-UINT

[fixtures/cases.json:L137](fixtures/cases.json#L137); effective profile StandardDDM; 3 assertion record(s): adapter replace-nested-uint → exit 0; cli nested-field → exit 0; cli field → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.7.3. Manifest defines STD-NEST-RECORD-FIELD-ID

[fixtures/cases.json:L143](fixtures/cases.json#L143); effective profile StandardDDM; 1 assertion record(s): cli validate → exit 1/invalid_structure. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.7.4. Independently review nested-values.md block 2

Verify SHA-256, decoded bytes, authority at pinned revision, expected values/errors, mutation controls and reviewer; mark approved only after review.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 16.7.5. Execute reviewed nested-values.md block 2 scenarios and publish evidence

Run all applicable assertions under pinned required configurations and adapters; record actual results; no inferred PASS.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 16.8. StandardDDM 1.1 — map and set (map-set.md block 1)

Source [map-set.md](fixtures/map-set.md), block 1; SHA-256 `c699ced561cff57a2f99f4d775f4e466377aee15b83692989c8300589a25390e`; governing reference `FORMAT-1.1.md#map-and-set-with-scalar-identities`; review `candidate`; 2 scenario(s). Verify independent expectation before approving.

#### 16.8.1. Manifest defines STD-MAP-SET

[fixtures/cases.json:L150](fixtures/cases.json#L150); effective profile StandardDDM; 3 assertion record(s): cli validate → exit 0; cli field → exit 0; cli field → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.8.2. Manifest defines STD-SET-DUPLICATE

[fixtures/cases.json:L156](fixtures/cases.json#L156); effective profile StandardDDM; 1 assertion record(s): cli validate → exit 1/invalid_structure. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.8.3. Independently review map-set.md block 1

Verify SHA-256, decoded bytes, authority at pinned revision, expected values/errors, mutation controls and reviewer; mark approved only after review.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 16.8.4. Execute reviewed map-set.md block 1 scenarios and publish evidence

Run all applicable assertions under pinned required configurations and adapters; record actual results; no inferred PASS.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 16.9. StandardDDM 1.1 — scalar fields (scalar-values.md block 1)

Source [scalar-values.md](fixtures/scalar-values.md), block 1; SHA-256 `53fd9b525a44055848d089f8381bd5516f77d1c7024570b8f9e87f026b75342e`; governing reference `FORMAT-1.1.md#additional-scalar-values`; review `candidate`; 3 scenario(s). Verify independent expectation before approving.

#### 16.9.1. Manifest defines STD-SCALARS

[fixtures/cases.json:L163](fixtures/cases.json#L163); effective profile StandardDDM; 5 assertion record(s): cli validate → exit 0; cli field → exit 0; cli field → exit 0; cli field → exit 0; cli field → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.9.2. Manifest defines STD-SCALARS-EMPTY-EXPONENT

[fixtures/cases.json:L171](fixtures/cases.json#L171); effective profile StandardDDM; 1 assertion record(s): cli validate → exit 1/invalid_structure. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.9.3. Manifest defines STD-SCALARS-FLOAT-WIDTH

[fixtures/cases.json:L175](fixtures/cases.json#L175); effective profile StandardDDM; 1 assertion record(s): cli field → exit 1/invalid_structure. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.9.4. Independently review scalar-values.md block 1

Verify SHA-256, decoded bytes, authority at pinned revision, expected values/errors, mutation controls and reviewer; mark approved only after review.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 16.9.5. Execute reviewed scalar-values.md block 1 scenarios and publish evidence

Run all applicable assertions under pinned required configurations and adapters; record actual results; no inferred PASS.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 16.10. StandardDDM 1.1 — dynamic and opaque fields (dynamic-field.md block 1)

Source [dynamic-field.md](fixtures/dynamic-field.md), block 1; SHA-256 `9d2bfb4aa42485a3d18ab1d2c98045219569a641dd671701300b3401658b24f3`; governing reference `FORMAT-1.1.md#dynamic-and-opaque-fields`; review `candidate`; 2 scenario(s). Verify independent expectation before approving.

#### 16.10.1. Manifest defines STD-DYNAMIC-OPAQUE

[fixtures/cases.json:L182](fixtures/cases.json#L182); effective profile StandardDDM; 3 assertion record(s): cli validate → exit 0; cli field → exit 0; cli field → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.10.2. Manifest defines STD-DYNAMIC-RECURSIVE

[fixtures/cases.json:L188](fixtures/cases.json#L188); effective profile StandardDDM; 1 assertion record(s): cli validate → exit 1/unsupported_feature. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.10.3. Independently review dynamic-field.md block 1

Verify SHA-256, decoded bytes, authority at pinned revision, expected values/errors, mutation controls and reviewer; mark approved only after review.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 16.10.4. Execute reviewed dynamic-field.md block 1 scenarios and publish evidence

Run all applicable assertions under pinned required configurations and adapters; record actual results; no inferred PASS.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 16.11. SchemaDDM 1.0 — fixed and inline record (profile-records.md block 1)

Source [profile-records.md](fixtures/profile-records.md), block 1; SHA-256 `44f949af3f0a327421ff8c9a17af1f1970fdc444d6135de272cae718e3dc8acd`; governing reference `BOOTSTRAP-DRAFT.md#schema-directed-record-sequences`; review `candidate`; 3 scenario(s). Verify independent expectation before approving.

#### 16.11.1. Manifest defines SCH-INLINE-FRAMING

[fixtures/cases.json:L195](fixtures/cases.json#L195); effective profile SchemaDDM; 2 assertion record(s): cli validate → exit 0; cli analyze → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.11.2. Manifest defines SCH-INLINE-RECORD-BOUNDARY

[fixtures/cases.json:L200](fixtures/cases.json#L200); effective profile SchemaDDM; 1 assertion record(s): cli validate → exit 1/truncated_input. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.11.3. Manifest defines SCH-RECORD-ACCESS

[fixtures/cases.json:L204](fixtures/cases.json#L204); effective profile SchemaDDM; 2 assertion record(s): cli record → exit 0; cli record → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.11.4. Independently review profile-records.md block 1

Verify SHA-256, decoded bytes, authority at pinned revision, expected values/errors, mutation controls and reviewer; mark approved only after review.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 16.11.5. Execute reviewed profile-records.md block 1 scenarios and publish evidence

Run all applicable assertions under pinned required configurations and adapters; record actual results; no inferred PASS.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 16.12. PackedDDM 1.0 — fixed record array (profile-records.md block 2)

Source [profile-records.md](fixtures/profile-records.md), block 2; SHA-256 `ecfba9ef1fb4c069894a823cab514935d34d53bb1c76209dcdb10a50de21df8e`; governing reference `BOOTSTRAP-DRAFT.md#schema-directed-record-sequences`; review `candidate`; 3 scenario(s). Verify independent expectation before approving.

#### 16.12.1. Manifest defines PCK-RECORD-FRAMING

[fixtures/cases.json:L212](fixtures/cases.json#L212); effective profile PackedDDM; 2 assertion record(s): cli validate → exit 0; cli analyze → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.12.2. Manifest defines PCK-RECORD-TRUNCATED

[fixtures/cases.json:L217](fixtures/cases.json#L217); effective profile PackedDDM; 1 assertion record(s): cli validate → exit 1/truncated_input. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.12.3. Manifest defines PCK-RECORD-ACCESS

[fixtures/cases.json:L221](fixtures/cases.json#L221); effective profile PackedDDM; 2 assertion record(s): cli record → exit 0; cli record → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.12.4. Independently review profile-records.md block 2

Verify SHA-256, decoded bytes, authority at pinned revision, expected values/errors, mutation controls and reviewer; mark approved only after review.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 16.12.5. Execute reviewed profile-records.md block 2 scenarios and publish evidence

Run all applicable assertions under pinned required configurations and adapters; record actual results; no inferred PASS.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 16.13. SchemaDDM 1.1 — nullable optional with defaults (schema-defaults.md block 1)

Source [schema-defaults.md](fixtures/schema-defaults.md), block 1; SHA-256 `7ae5e40e36803479160e73acdad8c0bbf4ecd02d4bb8c30a5c179dbe6eb2553e`; governing reference `FORMAT-1.1.md#schemaddm-defaults`; review `candidate`; 3 scenario(s). Verify independent expectation before approving.

#### 16.13.1. Manifest defines SCH-DEFAULTS-FRAMING

[fixtures/cases.json:L229](fixtures/cases.json#L229); effective profile SchemaDDM; 2 assertion record(s): cli validate → exit 0; cli analyze → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.13.2. Manifest defines SCH-DEFAULTS-REQUIRED

[fixtures/cases.json:L234](fixtures/cases.json#L234); effective profile SchemaDDM; 1 assertion record(s): cli validate → exit 1/invalid_structure. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.13.3. Manifest defines SCH-DEFAULT-ACCESS

[fixtures/cases.json:L238](fixtures/cases.json#L238); effective profile SchemaDDM; 3 assertion record(s): cli record → exit 3; cli record → exit 0; cli record → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.13.4. Independently review schema-defaults.md block 1

Verify SHA-256, decoded bytes, authority at pinned revision, expected values/errors, mutation controls and reviewer; mark approved only after review.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 16.13.5. Execute reviewed schema-defaults.md block 1 scenarios and publish evidence

Run all applicable assertions under pinned required configurations and adapters; record actual results; no inferred PASS.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 16.14. SchemaDDM 1.1 — fixed prefix and offset tail (schema-offset-tail.md block 1)

Source [schema-offset-tail.md](fixtures/schema-offset-tail.md), block 1; SHA-256 `ecd5af8b16c8d44fc3c44b2f61fc421f7b32a98ec4a42b38661cb82ba0a9f859`; governing reference `FORMAT-1.1.md#schemaddm-fixed-prefix-and-offset-indexed-tail`; review `candidate`; 2 scenario(s). Verify independent expectation before approving.

#### 16.14.1. Manifest defines SCH-OFFSET-TAIL-FRAMING

[fixtures/cases.json:L247](fixtures/cases.json#L247); effective profile SchemaDDM; 2 assertion record(s): cli validate → exit 0; cli analyze → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.14.2. Manifest defines SCH-OFFSET-TAIL-OUTSIDE

[fixtures/cases.json:L252](fixtures/cases.json#L252); effective profile SchemaDDM; 1 assertion record(s): cli validate → exit 1/invalid_structure. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.14.3. Independently review schema-offset-tail.md block 1

Verify SHA-256, decoded bytes, authority at pinned revision, expected values/errors, mutation controls and reviewer; mark approved only after review.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 16.14.4. Execute reviewed schema-offset-tail.md block 1 scenarios and publish evidence

Run all applicable assertions under pinned required configurations and adapters; record actual results; no inferred PASS.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 16.15. SchemaDDM 1.1 — capacity slot with overflow (schema-capacity.md block 1)

Source [schema-capacity.md](fixtures/schema-capacity.md), block 1; SHA-256 `464c91be9f7d12d46ebcb96e2f31b0790e17133bd564e11a84bfa86e281d4125`; governing reference `FORMAT-1.1.md#schemaddm-capacity-slots-with-overflow-storage`; review `candidate`; 3 scenario(s). Verify independent expectation before approving.

#### 16.15.1. Manifest defines SCH-CAPACITY-FRAMING

[fixtures/cases.json:L259](fixtures/cases.json#L259); effective profile SchemaDDM; 2 assertion record(s): cli validate → exit 0; cli analyze → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.15.2. Manifest defines SCH-CAPACITY-OVERFLOW-GAP

[fixtures/cases.json:L264](fixtures/cases.json#L264); effective profile SchemaDDM; 1 assertion record(s): cli validate → exit 1/invalid_structure. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.15.3. Manifest defines SCH-CAPACITY-PADDING

[fixtures/cases.json:L268](fixtures/cases.json#L268); effective profile SchemaDDM; 1 assertion record(s): cli validate → exit 1/invalid_structure. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.15.4. Independently review schema-capacity.md block 1

Verify SHA-256, decoded bytes, authority at pinned revision, expected values/errors, mutation controls and reviewer; mark approved only after review.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 16.15.5. Execute reviewed schema-capacity.md block 1 scenarios and publish evidence

Run all applicable assertions under pinned required configurations and adapters; record actual results; no inferred PASS.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 16.16. PackedDDM 1.1 — run length (packed-rle.md block 1)

Source [packed-rle.md](fixtures/packed-rle.md), block 1; SHA-256 `1b2747f4cf67ca883afec96f6b53d7ed0901432e94557a4e8cb7eb4fd62c9ce8`; governing reference `FORMAT-1.1.md#packedddm-run-length-encoded-sequence`; review `candidate`; 4 scenario(s). Verify independent expectation before approving.

#### 16.16.1. Manifest defines PCK-RLE

[fixtures/cases.json:L275](fixtures/cases.json#L275); effective profile PackedDDM; 6 assertion record(s): cli validate → exit 0; cli element → exit 0; cli element → exit 0; cli element → exit 0; cli element → exit 0; cli element → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.16.2. Manifest defines PCK-RLE-ZERO

[fixtures/cases.json:L284](fixtures/cases.json#L284); effective profile PackedDDM; 1 assertion record(s): cli validate → exit 1/invalid_structure. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.16.3. Manifest defines PCK-RLE-COUNT

[fixtures/cases.json:L288](fixtures/cases.json#L288); effective profile PackedDDM; 1 assertion record(s): cli validate → exit 1/invalid_structure. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.16.4. Manifest defines PCK-RLE-TRUNCATED

[fixtures/cases.json:L292](fixtures/cases.json#L292); effective profile PackedDDM; 1 assertion record(s): cli validate → exit 1/truncated_input. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.16.5. Independently review packed-rle.md block 1

Verify SHA-256, decoded bytes, authority at pinned revision, expected values/errors, mutation controls and reviewer; mark approved only after review.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 16.16.6. Execute reviewed packed-rle.md block 1 scenarios and publish evidence

Run all applicable assertions under pinned required configurations and adapters; record actual results; no inferred PASS.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 16.17. PackedDDM 1.1 — bit packed uint (packed-bits.md block 1)

Source [packed-bits.md](fixtures/packed-bits.md), block 1; SHA-256 `0906a51a74619bcfa7c3f5ecb9715f6258c9f49ded75214191537dfbf940f049`; governing reference `FORMAT-1.1.md#packedddm-bit-packed-uint-sequence`; review `candidate`; 3 scenario(s). Verify independent expectation before approving.

#### 16.17.1. Manifest defines PCK-BITS

[fixtures/cases.json:L299](fixtures/cases.json#L299); effective profile PackedDDM; 5 assertion record(s): cli validate → exit 0; cli element → exit 0; cli element → exit 0; cli element → exit 0; cli element → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.17.2. Manifest defines PCK-BITS-PADDING

[fixtures/cases.json:L307](fixtures/cases.json#L307); effective profile PackedDDM; 1 assertion record(s): cli validate → exit 1/invalid_structure. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.17.3. Manifest defines PCK-BITS-TRUNCATED

[fixtures/cases.json:L311](fixtures/cases.json#L311); effective profile PackedDDM; 1 assertion record(s): cli validate → exit 1/truncated_input. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.17.4. Independently review packed-bits.md block 1

Verify SHA-256, decoded bytes, authority at pinned revision, expected values/errors, mutation controls and reviewer; mark approved only after review.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 16.17.5. Execute reviewed packed-bits.md block 1 scenarios and publish evidence

Run all applicable assertions under pinned required configurations and adapters; record actual results; no inferred PASS.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 16.18. PackedDDM 1.1 — dictionary (packed-dictionary.md block 1)

Source [packed-dictionary.md](fixtures/packed-dictionary.md), block 1; SHA-256 `c8c9c373304c6a790a9e82188274d29565be3bc68b00a2a5ffa051d21f6f01af`; governing reference `FORMAT-1.1.md#packedddm-dictionary-sequence`; review `candidate`; 3 scenario(s). Verify independent expectation before approving.

#### 16.18.1. Manifest defines PCK-DICTIONARY

[fixtures/cases.json:L318](fixtures/cases.json#L318); effective profile PackedDDM; 4 assertion record(s): cli validate → exit 0; cli element → exit 0; cli element → exit 0; cli element → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.18.2. Manifest defines PCK-DICTIONARY-INDEX

[fixtures/cases.json:L325](fixtures/cases.json#L325); effective profile PackedDDM; 2 assertion record(s): cli element → exit 0; cli validate → exit 1. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.18.3. Manifest defines PCK-DICTIONARY-REPACK

[fixtures/cases.json:L330](fixtures/cases.json#L330); effective profile PackedDDM; 5 assertion record(s): cli repack → exit 0; cli validate → exit 0; cli element → exit 0; cli element → exit 0; cli element → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.18.4. Independently review packed-dictionary.md block 1

Verify SHA-256, decoded bytes, authority at pinned revision, expected values/errors, mutation controls and reviewer; mark approved only after review.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 16.18.5. Execute reviewed packed-dictionary.md block 1 scenarios and publish evidence

Run all applicable assertions under pinned required configurations and adapters; record actual results; no inferred PASS.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 16.19. BlobDDM 1.1 — raw chunks (blob-chunks.md block 1)

Source [blob-chunks.md](fixtures/blob-chunks.md), block 1; SHA-256 `bafc655724de865747ddc4a741e23385bb31d83f4d0b96ed08ac1200fa8d2968`; governing reference `FORMAT-1.1.md#chunked-blobddm`; review `candidate`; 3 scenario(s). Verify independent expectation before approving.

#### 16.19.1. Manifest defines BLOB-RAW

[fixtures/cases.json:L341](fixtures/cases.json#L341); effective profile BlobDDM; 3 assertion record(s): cli validate → exit 0; cli element → exit 0; cli element → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.19.2. Manifest defines BLOB-CROSS-CHUNK-RANGE

[fixtures/cases.json:L347](fixtures/cases.json#L347); effective profile BlobDDM; 3 assertion record(s): cli blob-range → exit 0; cli blob-range → exit 0; cli blob-range → exit 1/invalid_structure. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.19.3. Manifest defines BLOB-RAW-CHECKSUM

[fixtures/cases.json:L353](fixtures/cases.json#L353); effective profile BlobDDM; 3 assertion record(s): cli element → exit 0; cli blob-range → exit 1/integrity_failure; cli validate → exit 1/integrity_failure. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.19.4. Independently review blob-chunks.md block 1

Verify SHA-256, decoded bytes, authority at pinned revision, expected values/errors, mutation controls and reviewer; mark approved only after review.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 16.19.5. Execute reviewed blob-chunks.md block 1 scenarios and publish evidence

Run all applicable assertions under pinned required configurations and adapters; record actual results; no inferred PASS.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 16.20. BlobDDM 1.1 — zstd chunks (blob-chunks.md block 2)

Source [blob-chunks.md](fixtures/blob-chunks.md), block 2; SHA-256 `c2a40fd69379734eb3f80725391caac54d19f065e10e4f029fa7b81678bbcd68`; governing reference `FORMAT-1.1.md#chunked-blobddm`; review `candidate`; 3 scenario(s). Verify independent expectation before approving.

#### 16.20.1. Manifest defines BLOB-ZSTD-FRAMING

[fixtures/cases.json:L362](fixtures/cases.json#L362); effective profile BlobDDM; 1 assertion record(s): cli analyze → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.20.2. Manifest defines BLOB-ZSTD-DECODE

[fixtures/cases.json:L366](fixtures/cases.json#L366); effective profile BlobDDM; 2 assertion record(s): cli element → exit 0 (conditional); cli element → exit 1 (conditional). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.20.3. Manifest defines BLOB-ZSTD-CHECKSUM

[fixtures/cases.json:L371](fixtures/cases.json#L371); effective profile BlobDDM; 1 assertion record(s): cli validate → exit 1/integrity_failure. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.20.4. Independently review blob-chunks.md block 2

Verify SHA-256, decoded bytes, authority at pinned revision, expected values/errors, mutation controls and reviewer; mark approved only after review.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 16.20.5. Execute reviewed blob-chunks.md block 2 scenarios and publish evidence

Run all applicable assertions under pinned required configurations and adapters; record actual results; no inferred PASS.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 16.21. ContainerDDM 1.1 — AES-256-GCM section (container-encrypted.md block 1)

Source [container-encrypted.md](fixtures/container-encrypted.md), block 1; SHA-256 `3e7cb67aea6030ae339d3d29d8b4578ad0963c38757d99581901baf13dcf329a`; governing reference `FORMAT-1.1.md#authenticated-containerddm-sections`; review `candidate`; 4 scenario(s). Verify independent expectation before approving.

#### 16.21.1. Manifest defines CNT-AES-DIRECTORY

[fixtures/cases.json:L378](fixtures/cases.json#L378); effective profile ContainerDDM; 1 assertion record(s): cli analyze → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.21.2. Manifest defines CNT-AES-AUTHENTICATION

[fixtures/cases.json:L382](fixtures/cases.json#L382); effective profile ContainerDDM; 2 assertion record(s): adapter fixture-auth → exit 0 (conditional); adapter fixture-auth → exit 1/provider_unavailable (conditional). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.21.3. Manifest defines CNT-AES-TAMPER

[fixtures/cases.json:L386](fixtures/cases.json#L386); effective profile ContainerDDM; 2 assertion record(s): adapter fixture-auth → exit 1/integrity_failure (conditional); adapter fixture-auth → exit 1/provider_unavailable (conditional). 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.21.4. Manifest defines CNT-AES-ACCESS-DENIED

[fixtures/cases.json:L391](fixtures/cases.json#L391); effective profile ContainerDDM; 2 assertion record(s): cli validate → exit 1 (conditional); cli validate → exit 1 (conditional). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.21.5. Independently review container-encrypted.md block 1

Verify SHA-256, decoded bytes, authority at pinned revision, expected values/errors, mutation controls and reviewer; mark approved only after review.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 16.21.6. Execute reviewed container-encrypted.md block 1 scenarios and publish evidence

Run all applicable assertions under pinned required configurations and adapters; record actual results; no inferred PASS.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 16.22. StandardDDM 1.0 — snapshot base field root (snapshot-delta.md block 1)

Source [snapshot-delta.md](fixtures/snapshot-delta.md), block 1; SHA-256 `ff709bf94a89532f5b3e2542379d2ac37255c2285c11e98896ed9c8c648f3fd4`; governing reference `BOOTSTRAP-DRAFT.md#bootstrap-and-standardddm-field-root-candidate`; review `candidate`; 4 scenario(s). Verify independent expectation before approving.

#### 16.22.1. Manifest defines STD-SNAPSHOT-BASE

[fixtures/cases.json:L399](fixtures/cases.json#L399); effective profile StandardDDM; 2 assertion record(s): cli validate → exit 0; cli field → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.22.2. Manifest defines IMMUTABLE-BLOCK-MANIFEST

[fixtures/cases.json:L404](fixtures/cases.json#L404); effective profile ImmutableDDM; 2 assertion record(s): adapter write-block-manifest → exit 0 (conditional); adapter write-block-manifest → exit 1/provider_unavailable (conditional). 1 auxiliary input(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.22.3. Manifest defines IMMUTABLE-STREAMED-BLOCK-MANIFEST

[fixtures/cases.json:L405](fixtures/cases.json#L405); effective profile ImmutableDDM; 2 assertion record(s): adapter write-streamed-block-manifest → exit 0 (conditional); adapter write-streamed-block-manifest → exit 1/provider_unavailable (conditional). 1 auxiliary input(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.22.4. Manifest defines IMMUTABLE-SNAPSHOT-PUBLISH

[fixtures/cases.json:L406](fixtures/cases.json#L406); effective profile StandardDDM; 2 assertion record(s): cli snapshot → exit 0; cli snapshot → exit 1/destination_exists. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.22.5. Independently review snapshot-delta.md block 1

Verify SHA-256, decoded bytes, authority at pinned revision, expected values/errors, mutation controls and reviewer; mark approved only after review.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 16.22.6. Execute reviewed snapshot-delta.md block 1 scenarios and publish evidence

Run all applicable assertions under pinned required configurations and adapters; record actual results; no inferred PASS.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 16.23. DeltaDDM 1.1 — persistent edit (snapshot-delta.md block 2)

Source [snapshot-delta.md](fixtures/snapshot-delta.md), block 2; SHA-256 `1355deb6e497dc549c858176968b4355d1d1a0695a6c14740485297f4aad0c68`; governing reference `FORMAT-1.1.md#persistent-snapshot-deltas`; review `candidate`; 4 scenario(s). Verify independent expectation before approving.

#### 16.23.1. Manifest defines DELTA-EDIT-FRAMING

[fixtures/cases.json:L414](fixtures/cases.json#L414); effective profile DeltaDDM; 2 assertion record(s): cli validate → exit 0; cli analyze → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.23.2. Manifest defines DELTA-EDIT-APPLY

[fixtures/cases.json:L419](fixtures/cases.json#L419); effective profile DeltaDDM; 2 assertion record(s): cli delta-apply → exit 0 (conditional); cli delta-apply → exit 1/provider_unavailable (conditional). 1 auxiliary input(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.23.3. Manifest defines DELTA-EDIT-TARGET-DIGEST

[fixtures/cases.json:L425](fixtures/cases.json#L425); effective profile DeltaDDM; 2 assertion record(s): cli validate → exit 0; cli delta-apply → exit 1/integrity_failure (conditional). 1 checked byte mutation(s). 1 auxiliary input(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.23.4. Manifest defines DELTA-EDIT-REMOVAL

[fixtures/cases.json:L432](fixtures/cases.json#L432); effective profile DeltaDDM; 1 assertion record(s): cli validate → exit 1/invalid_structure. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.23.5. Independently review snapshot-delta.md block 2

Verify SHA-256, decoded bytes, authority at pinned revision, expected values/errors, mutation controls and reviewer; mark approved only after review.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 16.23.6. Execute reviewed snapshot-delta.md block 2 scenarios and publish evidence

Run all applicable assertions under pinned required configurations and adapters; record actual results; no inferred PASS.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 16.24. StandardDDM 1.0 — offset indexed nullable list (complete-layouts.md block 1)

Source [complete-layouts.md](fixtures/complete-layouts.md), block 1; SHA-256 `b63c1ad96f1e2e035fc4736c8dd63eb169eff9f6d41d815ab247157cb9b2011b`; governing reference `BOOTSTRAP-DRAFT.md#offset-indexed-standardddm-lists`; review `candidate`; 2 scenario(s). Verify independent expectation before approving.

#### 16.24.1. Manifest defines STD-OFFSETS

[fixtures/cases.json:L439](fixtures/cases.json#L439); effective profile StandardDDM; 6 assertion record(s): cli validate → exit 0; cli element → exit 0; cli element → exit 0; cli element → exit 0; cli element → exit 0; cli element → exit 3. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.24.2. Manifest defines STD-OFFSETS-DECREASING

[fixtures/cases.json:L448](fixtures/cases.json#L448); effective profile StandardDDM; 1 assertion record(s): cli validate → exit 1/invalid_structure. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.24.3. Independently review complete-layouts.md block 1

Verify SHA-256, decoded bytes, authority at pinned revision, expected values/errors, mutation controls and reviewer; mark approved only after review.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 16.24.4. Execute reviewed complete-layouts.md block 1 scenarios and publish evidence

Run all applicable assertions under pinned required configurations and adapters; record actual results; no inferred PASS.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 16.25. StandardDDM 1.1 — mixed root (complete-layouts.md block 2)

Source [complete-layouts.md](fixtures/complete-layouts.md), block 2; SHA-256 `fcfa2379d3b8c342d64567c953a9c7cd3fd13fdcbf19b47373b135aae20e48e5`; governing reference `FORMAT-1.1.md#standardddm-mixed-root`; review `candidate`; 2 scenario(s). Verify independent expectation before approving.

#### 16.25.1. Manifest defines STD-MIXED

[fixtures/cases.json:L455](fixtures/cases.json#L455); effective profile StandardDDM; 3 assertion record(s): cli validate → exit 0; cli field → exit 0; cli element → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.25.2. Manifest defines STD-MIXED-OVERLAP

[fixtures/cases.json:L461](fixtures/cases.json#L461); effective profile StandardDDM; 1 assertion record(s): cli validate → exit 1/invalid_structure. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.25.3. Independently review complete-layouts.md block 2

Verify SHA-256, decoded bytes, authority at pinned revision, expected values/errors, mutation controls and reviewer; mark approved only after review.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 16.25.4. Execute reviewed complete-layouts.md block 2 scenarios and publish evidence

Run all applicable assertions under pinned required configurations and adapters; record actual results; no inferred PASS.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 16.26. PackedDDM 1.0 — variable-width list (complete-layouts.md block 3)

Source [complete-layouts.md](fixtures/complete-layouts.md), block 3; SHA-256 `e05d9dbab007e2878b1adc914e44190db5a2c5505e15235ccafdfd79db8942c6`; governing reference `BOOTSTRAP-DRAFT.md#packedddm-scalar-sequence-candidate`; review `candidate`; 2 scenario(s). Verify independent expectation before approving.

#### 16.26.1. Manifest defines PCK-VAR

[fixtures/cases.json:L468](fixtures/cases.json#L468); effective profile PackedDDM; 4 assertion record(s): cli validate → exit 0; cli element → exit 0; cli element → exit 0; cli element → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.26.2. Manifest defines PCK-VAR-TRUNCATED

[fixtures/cases.json:L475](fixtures/cases.json#L475); effective profile PackedDDM; 1 assertion record(s): cli validate → exit 1/truncated_input. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.26.3. Independently review complete-layouts.md block 3

Verify SHA-256, decoded bytes, authority at pinned revision, expected values/errors, mutation controls and reviewer; mark approved only after review.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 16.26.4. Execute reviewed complete-layouts.md block 3 scenarios and publish evidence

Run all applicable assertions under pinned required configurations and adapters; record actual results; no inferred PASS.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 16.27. PackedDDM 1.0 — fixed-width list (complete-layouts.md block 4)

Source [complete-layouts.md](fixtures/complete-layouts.md), block 4; SHA-256 `e3075105534d3eb0bd35c24a96c8283fc9e9960fcca14c3075461083ee50b4a3`; governing reference `BOOTSTRAP-DRAFT.md#packedddm-scalar-sequence-candidate`; review `candidate`; 3 scenario(s). Verify independent expectation before approving.

#### 16.27.1. Manifest defines PCK-FIX

[fixtures/cases.json:L482](fixtures/cases.json#L482); effective profile PackedDDM; 5 assertion record(s): cli validate → exit 0; cli element → exit 0; cli element → exit 0; cli element → exit 0; cli element → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.27.2. Manifest defines PCK-WRITER-INDEPENDENT

[fixtures/cases.json:L490](fixtures/cases.json#L490); effective profile PackedDDM; 1 assertion record(s): adapter write-packed → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.27.3. Manifest defines PCK-FIX-TRUNCATED

[fixtures/cases.json:L493](fixtures/cases.json#L493); effective profile PackedDDM; 1 assertion record(s): cli validate → exit 1/truncated_input. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.27.4. Independently review complete-layouts.md block 4

Verify SHA-256, decoded bytes, authority at pinned revision, expected values/errors, mutation controls and reviewer; mark approved only after review.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 16.27.5. Execute reviewed complete-layouts.md block 4 scenarios and publish evidence

Run all applicable assertions under pinned required configurations and adapters; record actual results; no inferred PASS.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 16.28. PackedDDM 1.0 — block adaptive list (complete-layouts.md block 5)

Source [complete-layouts.md](fixtures/complete-layouts.md), block 5; SHA-256 `6fa064ae8efa7ba6b51a47280d8c4c7716e3fd981dd59898677d96593b55ed73`; governing reference `BOOTSTRAP-DRAFT.md#packedddm-scalar-sequence-candidate`; review `candidate`; 2 scenario(s). Verify independent expectation before approving.

#### 16.28.1. Manifest defines PCK-ADAPT

[fixtures/cases.json:L500](fixtures/cases.json#L500); effective profile PackedDDM; 5 assertion record(s): cli validate → exit 0; cli element → exit 0; cli element → exit 0; cli element → exit 0; cli element → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.28.2. Manifest defines PCK-ADAPT-TRUNCATED

[fixtures/cases.json:L508](fixtures/cases.json#L508); effective profile PackedDDM; 1 assertion record(s): cli validate → exit 1/truncated_input. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.28.3. Independently review complete-layouts.md block 5

Verify SHA-256, decoded bytes, authority at pinned revision, expected values/errors, mutation controls and reviewer; mark approved only after review.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 16.28.4. Execute reviewed complete-layouts.md block 5 scenarios and publish evidence

Run all applicable assertions under pinned required configurations and adapters; record actual results; no inferred PASS.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 16.29. SchemaDDM 1.0 — fixed record sequence (complete-layouts.md block 6)

Source [complete-layouts.md](fixtures/complete-layouts.md), block 6; SHA-256 `9d5c6d0b7f148e615876be3c185d87dde784214e832fcc9bc0ca8f9ab3473381`; governing reference `BOOTSTRAP-DRAFT.md#schema-directed-record-sequences`; review `candidate`; 2 scenario(s). Verify independent expectation before approving.

#### 16.29.1. Manifest defines SCH-FIXED-FRAMING

[fixtures/cases.json:L515](fixtures/cases.json#L515); effective profile SchemaDDM; 2 assertion record(s): cli validate → exit 0; cli analyze → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.29.2. Manifest defines SCH-FIXED-TRUNCATED

[fixtures/cases.json:L520](fixtures/cases.json#L520); effective profile SchemaDDM; 1 assertion record(s): cli validate → exit 1/truncated_input. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.29.3. Independently review complete-layouts.md block 6

Verify SHA-256, decoded bytes, authority at pinned revision, expected values/errors, mutation controls and reviewer; mark approved only after review.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 16.29.4. Execute reviewed complete-layouts.md block 6 scenarios and publish evidence

Run all applicable assertions under pinned required configurations and adapters; record actual results; no inferred PASS.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 16.30. SchemaDDM 1.0 — optional and nullable fields (complete-layouts.md block 7)

Source [complete-layouts.md](fixtures/complete-layouts.md), block 7; SHA-256 `77fed0ebb80749a1910dba47d1ab33029160b02bd3587f4ab158940e776dd675`; governing reference `BOOTSTRAP-DRAFT.md#nullable-and-optional-schemaddm-records`; review `candidate`; 4 scenario(s). Verify independent expectation before approving.

#### 16.30.1. Manifest defines SCH-NULLABLE-FRAMING

[fixtures/cases.json:L527](fixtures/cases.json#L527); effective profile SchemaDDM; 2 assertion record(s): cli validate → exit 0; cli analyze → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.30.2. Manifest defines SCH-WRITER-INDEPENDENT

[fixtures/cases.json:L532](fixtures/cases.json#L532); effective profile SchemaDDM; 1 assertion record(s): adapter write-schema → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.30.3. Manifest defines SCH-REVISION-COMPATIBILITY

[fixtures/cases.json:L535](fixtures/cases.json#L535); effective profile SchemaDDM; 3 assertion record(s): adapter migrate-nullable-schema → exit 0; cli record → exit 0; cli record → exit 0. 1 auxiliary input(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.30.4. Manifest defines SCH-NULLABLE-TRUNCATED

[fixtures/cases.json:L536](fixtures/cases.json#L536); effective profile SchemaDDM; 1 assertion record(s): cli validate → exit 1/truncated_input. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.30.5. Independently review complete-layouts.md block 7

Verify SHA-256, decoded bytes, authority at pinned revision, expected values/errors, mutation controls and reviewer; mark approved only after review.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 16.30.6. Execute reviewed complete-layouts.md block 7 scenarios and publish evidence

Run all applicable assertions under pinned required configurations and adapters; record actual results; no inferred PASS.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 16.31. ContainerDDM 1.0 — mixed profile directory (complete-layouts.md block 8)

Source [complete-layouts.md](fixtures/complete-layouts.md), block 8; SHA-256 `f2826aaa1d5fdf0535a00d3c7193603272179b1b693833f5efd15e022b387e6c`; governing reference `BOOTSTRAP-DRAFT.md#mixed-profile-containerddm-candidate`; review `candidate`; 6 scenario(s). Verify independent expectation before approving.

#### 16.31.1. Manifest defines CNT-MIXED

[fixtures/cases.json:L543](fixtures/cases.json#L543); effective profile ContainerDDM; 2 assertion record(s): cli validate → exit 0; cli analyze → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.31.2. Manifest defines CNT-SECTION-ACCESS

[fixtures/cases.json:L548](fixtures/cases.json#L548); effective profile ContainerDDM; 2 assertion record(s): adapter section-bytes → exit 0; adapter section-bytes → exit 3. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.31.3. Manifest defines CNT-WRITER-INDEPENDENT

[fixtures/cases.json:L552](fixtures/cases.json#L552); effective profile ContainerDDM; 1 assertion record(s): adapter write-container → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.31.4. Manifest defines CNT-UNKNOWN-REQUIRED

[fixtures/cases.json:L555](fixtures/cases.json#L555); effective profile ContainerDDM; 1 assertion record(s): cli validate → exit 1/unsupported_feature. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.31.5. Manifest defines CNT-SECTION-GAP

[fixtures/cases.json:L559](fixtures/cases.json#L559); effective profile ContainerDDM; 1 assertion record(s): cli validate → exit 1/invalid_structure. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.31.6. Manifest defines CNT-INVALID-CHILD

[fixtures/cases.json:L563](fixtures/cases.json#L563); effective profile ContainerDDM; 1 assertion record(s): cli validate → exit 1/invalid_magic. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.31.7. Independently review complete-layouts.md block 8

Verify SHA-256, decoded bytes, authority at pinned revision, expected values/errors, mutation controls and reviewer; mark approved only after review.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 16.31.8. Execute reviewed complete-layouts.md block 8 scenarios and publish evidence

Run all applicable assertions under pinned required configurations and adapters; record actual results; no inferred PASS.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 16.32. StandardDDM 1.1 — block adaptive list (complete-layouts.md block 9)

Source [complete-layouts.md](fixtures/complete-layouts.md), block 9; SHA-256 `554d961f6a44936b49b8d1dd385d30c6001cec486128bae31b3610b522b0f0ff`; governing reference `FORMAT-1.1.md#dynamic-and-opaque-fields`; review `candidate`; 3 scenario(s). Verify independent expectation before approving.

#### 16.32.1. Manifest defines STD-ADAPT

[fixtures/cases.json:L570](fixtures/cases.json#L570); effective profile StandardDDM; 5 assertion record(s): cli validate → exit 0; cli element → exit 0; cli element → exit 0; cli element → exit 0; cli element → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.32.2. Manifest defines LAZY-BUDGET-AND-METRICS

[fixtures/cases.json:L578](fixtures/cases.json#L578); effective profile LazyDDM; 1 assertion record(s): adapter lazy-list → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.32.3. Manifest defines STD-ADAPT-COUNT

[fixtures/cases.json:L581](fixtures/cases.json#L581); effective profile StandardDDM; 1 assertion record(s): cli validate → exit 1/invalid_structure. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.32.4. Independently review complete-layouts.md block 9

Verify SHA-256, decoded bytes, authority at pinned revision, expected values/errors, mutation controls and reviewer; mark approved only after review.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 16.32.5. Execute reviewed complete-layouts.md block 9 scenarios and publish evidence

Run all applicable assertions under pinned required configurations and adapters; record actual results; no inferred PASS.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 16.33. StandardDDM 1.1 — shared-schema records (complete-layouts.md block 10)

Source [complete-layouts.md](fixtures/complete-layouts.md), block 10; SHA-256 `40ebdddbc4b1bfad03ce600b64291f3617be9ed96c305c51d4d5afb16fb9c50a`; governing reference `FORMAT-1.1.md#dynamic-and-opaque-fields`; review `candidate`; 3 scenario(s). Verify independent expectation before approving.

#### 16.33.1. Manifest defines STD-SHARED-SCHEMA

[fixtures/cases.json:L588](fixtures/cases.json#L588); effective profile StandardDDM; 2 assertion record(s): cli validate → exit 0; cli analyze → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.33.2. Manifest defines STD-SHARED-SCHEMA-DUPLICATE

[fixtures/cases.json:L593](fixtures/cases.json#L593); effective profile StandardDDM; 1 assertion record(s): cli validate → exit 1/invalid_structure. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.33.3. Manifest defines STD-SHARED-SCHEMA-ACCESS

[fixtures/cases.json:L597](fixtures/cases.json#L597); effective profile StandardDDM; 2 assertion record(s): cli record → exit 0; cli record → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.33.4. Independently review complete-layouts.md block 10

Verify SHA-256, decoded bytes, authority at pinned revision, expected values/errors, mutation controls and reviewer; mark approved only after review.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 16.33.5. Execute reviewed complete-layouts.md block 10 scenarios and publish evidence

Run all applicable assertions under pinned required configurations and adapters; record actual results; no inferred PASS.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 16.34. StandardDDM 1.1 — list-root field registry (list-registry.md block 1)

Source [list-registry.md](fixtures/list-registry.md), block 1; SHA-256 `ad86af5055c115d12d2391ec15920614d54c03752012529e1b6790e8abf06c00`; governing reference `FORMAT-1.1.md#list-root-field-registry`; review `candidate`; 4 scenario(s). Verify independent expectation before approving.

#### 16.34.1. Manifest defines STD-LIST-REGISTRY

[fixtures/cases.json:L614](fixtures/cases.json#L614); effective profile StandardDDM; 4 assertion record(s): cli validate → exit 0; cli element-field → exit 0; cli element-field → exit 0; cli element-field → exit 3. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.34.2. Manifest defines STD-LIST-REGISTRY-OPTIONAL

[fixtures/cases.json:L657](fixtures/cases.json#L657); effective profile StandardDDM; 1 assertion record(s): cli validate → exit 1/invalid_structure. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.34.3. Manifest defines STD-LIST-REGISTRY-VERSION

[fixtures/cases.json:L677](fixtures/cases.json#L677); effective profile StandardDDM; 1 assertion record(s): cli validate → exit 1. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.34.4. Manifest defines STD-LIST-REGISTRY-DUPLICATE

[fixtures/cases.json:L697](fixtures/cases.json#L697); effective profile StandardDDM; 1 assertion record(s): cli validate → exit 1. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.34.5. Independently review list-registry.md block 1

Verify SHA-256, decoded bytes, authority at pinned revision, expected values/errors, mutation controls and reviewer; mark approved only after review.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 16.34.6. Execute reviewed list-registry.md block 1 scenarios and publish evidence

Run all applicable assertions under pinned required configurations and adapters; record actual results; no inferred PASS.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 16.35. BlobDDM 1.1 — LZ4 chunk (blob-codecs.md block 1)

Source [blob-codecs.md](fixtures/blob-codecs.md), block 1; SHA-256 `e956a6472effdaaefe6bf54bf21d60ec3581f430181bc52647de5c7b4d6f8b19`; governing reference `FORMAT-1.1.md#chunked-blobddm`; review `candidate`; 2 scenario(s). Verify independent expectation before approving.

#### 16.35.1. Manifest defines BLOB-LZ4-DECODE

[fixtures/cases.json:L719](fixtures/cases.json#L719); effective profile BlobDDM; 2 assertion record(s): cli blob-range → exit 0 (conditional); cli blob-range → exit 1 (conditional). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.35.2. Manifest defines BLOB-LZ4-CRC

[fixtures/cases.json:L720](fixtures/cases.json#L720); effective profile BlobDDM; 1 assertion record(s): cli validate → exit 1. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.35.3. Independently review blob-codecs.md block 1

Verify SHA-256, decoded bytes, authority at pinned revision, expected values/errors, mutation controls and reviewer; mark approved only after review.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 16.35.4. Execute reviewed blob-codecs.md block 1 scenarios and publish evidence

Run all applicable assertions under pinned required configurations and adapters; record actual results; no inferred PASS.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 16.36. BlobDDM 1.1 — DEFLATE chunk (blob-codecs.md block 2)

Source [blob-codecs.md](fixtures/blob-codecs.md), block 2; SHA-256 `9b801cd35e89326f22fb6539caede1fb3b4965db1435e59fa0d29027f3e09315`; governing reference `FORMAT-1.1.md#chunked-blobddm`; review `candidate`; 2 scenario(s). Verify independent expectation before approving.

#### 16.36.1. Manifest defines BLOB-DEFLATE-DECODE

[fixtures/cases.json:L723](fixtures/cases.json#L723); effective profile BlobDDM; 2 assertion record(s): cli blob-range → exit 0 (conditional); cli blob-range → exit 1 (conditional). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.36.2. Manifest defines BLOB-DEFLATE-CRC

[fixtures/cases.json:L724](fixtures/cases.json#L724); effective profile BlobDDM; 1 assertion record(s): cli validate → exit 1. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.36.3. Independently review blob-codecs.md block 2

Verify SHA-256, decoded bytes, authority at pinned revision, expected values/errors, mutation controls and reviewer; mark approved only after review.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 16.36.4. Execute reviewed blob-codecs.md block 2 scenarios and publish evidence

Run all applicable assertions under pinned required configurations and adapters; record actual results; no inferred PASS.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 16.37. SchemaDDM 1.1 — inline dynamic fields (schema-dynamic.md block 1)

Source [schema-dynamic.md](fixtures/schema-dynamic.md), block 1; SHA-256 `269b917d43e3be261e7e2f1d6a8f2dbde7736370cd8b643c1b5e085917c098d8`; governing reference `FORMAT-1.1.md#dynamic-and-opaque-fields`; review `candidate`; 2 scenario(s). Verify independent expectation before approving.

#### 16.37.1. Manifest defines SCH-INLINE-DYNAMIC

[fixtures/cases.json:L727](fixtures/cases.json#L727); effective profile SchemaDDM; 3 assertion record(s): cli validate → exit 0; cli record → exit 0; cli record → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.37.2. Manifest defines SCH-INLINE-DYNAMIC-RECURSIVE

[fixtures/cases.json:L728](fixtures/cases.json#L728); effective profile SchemaDDM; 2 assertion record(s): cli record → exit 0; cli validate → exit 1. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.37.3. Independently review schema-dynamic.md block 1

Verify SHA-256, decoded bytes, authority at pinned revision, expected values/errors, mutation controls and reviewer; mark approved only after review.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 16.37.4. Execute reviewed schema-dynamic.md block 1 scenarios and publish evidence

Run all applicable assertions under pinned required configurations and adapters; record actual results; no inferred PASS.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 16.38. SchemaDDM 1.1 — hybrid presence and capacity (schema-revisions.md block 2)

Source [schema-revisions.md](fixtures/schema-revisions.md), block 2; SHA-256 `5e862b31ee9f7f8e51ec0dec4459051173b939c988bcea5f3612f79850ca32e3`; governing reference `FORMAT-1.1.md#schemaddm-mode-12-with-presence-and-capacity`; review `candidate`; 3 scenario(s). Verify independent expectation before approving.

#### 16.38.1. Manifest defines SCH-HYBRID-RECORD

[fixtures/cases.json:L730](fixtures/cases.json#L730); effective profile SchemaDDM; 5 assertion record(s): cli validate → exit 0; cli record → exit 0; cli record → exit 0; cli record → exit 3; cli record → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.38.2. Manifest defines SCH-HYBRID-OFFSET

[fixtures/cases.json:L730](fixtures/cases.json#L730); effective profile SchemaDDM; 1 assertion record(s): cli validate → exit 1/invalid_structure. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.38.3. Manifest defines SCH-HYBRID-BITMAP

[fixtures/cases.json:L730](fixtures/cases.json#L730); effective profile SchemaDDM; 1 assertion record(s): cli validate → exit 1/invalid_structure. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.38.4. Independently review schema-revisions.md block 2

Verify SHA-256, decoded bytes, authority at pinned revision, expected values/errors, mutation controls and reviewer; mark approved only after review.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 16.38.5. Execute reviewed schema-revisions.md block 2 scenarios and publish evidence

Run all applicable assertions under pinned required configurations and adapters; record actual results; no inferred PASS.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 16.39. BlobDDM 1.1 — authenticated raw chunk (blob-authenticated.md block 1)

Source [blob-authenticated.md](fixtures/blob-authenticated.md), block 1; SHA-256 `f03e4cf0c2cd835f03b8c9a7353c6a6cf67ba992e487c5d9f73c1601688c7626`; governing reference `FORMAT-1.1.md#authenticated-blobddm-chunks`; review `candidate`; 3 scenario(s). Verify independent expectation before approving.

#### 16.39.1. Manifest defines BLOB-AUTHENTICATED

[fixtures/cases.json:L731](fixtures/cases.json#L731); effective profile BlobDDM; 3 assertion record(s): adapter blob-fixture → exit 0 (conditional); adapter blob-fixture → exit 1/provider_unavailable (conditional); cli validate → exit 1/key_unavailable (conditional). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.39.2. Manifest defines BLOB-AUTH-IDENTITY

[fixtures/cases.json:L731](fixtures/cases.json#L731); effective profile BlobDDM; 2 assertion record(s): adapter blob-fixture → exit 1/integrity_failure (conditional); adapter blob-fixture → exit 1/provider_unavailable (conditional). 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.39.3. Manifest defines BLOB-AUTH-STREAM-WRITER

[fixtures/cases.json:L731](fixtures/cases.json#L731); effective profile BlobDDM; 2 assertion record(s): adapter write-authenticated-stream → exit 0 (conditional); adapter write-authenticated-stream → exit 1/provider_unavailable (conditional). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.39.4. Independently review blob-authenticated.md block 1

Verify SHA-256, decoded bytes, authority at pinned revision, expected values/errors, mutation controls and reviewer; mark approved only after review.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 16.39.5. Execute reviewed blob-authenticated.md block 1 scenarios and publish evidence

Run all applicable assertions under pinned required configurations and adapters; record actual results; no inferred PASS.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 16.40. StandardDDM 1.1 — required local type registry (type-registry.md block 1)

Source [type-registry.md](fixtures/type-registry.md), block 1; SHA-256 `7e86c2c9885a90054360b080291475a1a455762e33e5b5061547934dc954e68a`; governing reference `FORMAT-1.1.md#document-local-custom-type-registry`; review `candidate`; 4 scenario(s). Verify independent expectation before approving.

#### 16.40.1. Manifest defines STD-CUSTOM-TYPE-SCALAR

[fixtures/cases.json:L732](fixtures/cases.json#L732); effective profile StandardDDM; 3 assertion record(s): cli validate → exit 0; cli field → exit 0; adapter custom-canonical → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.40.2. Manifest defines STD-CUSTOM-TYPE-LOCAL-ID

[fixtures/cases.json:L732](fixtures/cases.json#L732); effective profile StandardDDM; 1 assertion record(s): adapter compare-custom-canonical → exit 0. 1 auxiliary input(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.40.3. Manifest defines STD-CUSTOM-TYPE-NAMESPACE

[fixtures/cases.json:L732](fixtures/cases.json#L732); effective profile StandardDDM; 1 assertion record(s): adapter compare-custom-canonical → exit 0. 1 auxiliary input(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.40.4. Manifest defines STD-CUSTOM-TYPE-OPTIONAL-IGNORED

[fixtures/cases.json:L732](fixtures/cases.json#L732); effective profile StandardDDM; 1 assertion record(s): cli validate → exit 1/unsupported_feature. 1 checked byte mutation(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.40.5. Independently review type-registry.md block 1

Verify SHA-256, decoded bytes, authority at pinned revision, expected values/errors, mutation controls and reviewer; mark approved only after review.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 16.40.6. Execute reviewed type-registry.md block 1 scenarios and publish evidence

Run all applicable assertions under pinned required configurations and adapters; record actual results; no inferred PASS.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 16.41. SchemaDDM 1.1 — versioned physical layout catalog (schema-catalog.md block 2)

Source [schema-catalog.md](fixtures/schema-catalog.md), block 2; SHA-256 `f7559c640150f9dc6d911a3e313b1b3518e58a7ebf5f50afbf817a9c1cfcae20`; governing reference `SCHEMA-CATALOG-1.md`; review `candidate`; 2 scenario(s). Verify independent expectation before approving.

#### 16.41.1. Manifest defines SCH-CATALOG-OPEN

[fixtures/cases.json:L733](fixtures/cases.json#L733); effective profile SchemaDDM; 1 assertion record(s): adapter open-schema-catalog → exit 0. Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.41.2. Manifest defines SCH-CATALOG-WRITER

[fixtures/cases.json:L733](fixtures/cases.json#L733); effective profile SchemaDDM; 1 assertion record(s): adapter write-schema-catalog → exit 0. 1 auxiliary input(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.41.3. Independently review schema-catalog.md block 2

Verify SHA-256, decoded bytes, authority at pinned revision, expected values/errors, mutation controls and reviewer; mark approved only after review.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 16.41.4. Execute reviewed schema-catalog.md block 2 scenarios and publish evidence

Run all applicable assertions under pinned required configurations and adapters; record actual results; no inferred PASS.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

### 16.42. StandardDDM 1.1 — nested metadata width conversion (metadata-widths.md block 1)

Source [metadata-widths.md](fixtures/metadata-widths.md), block 1; SHA-256 `ee48a84c1d2b9cb88dc81d5e78412b99dc56a4b17a1ac8187f6ffc92d0d3f1fc`; governing reference `FORMAT-1.1.md#nested-standardddm-values`; review `candidate`; 1 scenario(s). Verify independent expectation before approving.

#### 16.42.1. Manifest defines STD-NEST-WIDTH-GROW

[fixtures/cases.json:L734](fixtures/cases.json#L734); effective profile StandardDDM; 1 assertion record(s): cli reencode-widths → exit 0. 1 auxiliary input(s). Definition observed at baseline only; review and execution remain separate.

**Acceptance:** Baseline evidence confirms this narrow definition/artifact only; recheck before extending the claim.

#### 16.42.2. Independently review metadata-widths.md block 1

Verify SHA-256, decoded bytes, authority at pinned revision, expected values/errors, mutation controls and reviewer; mark approved only after review.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

#### 16.42.3. Execute reviewed metadata-widths.md block 1 scenarios and publish evidence

Run all applicable assertions under pinned required configurations and adapters; record actual results; no inferred PASS.

**Acceptance:** Record the governing reviewed decision, exact case/operation, independent expected result, observed evidence or explicit blocker, and pinned revisions before checking this item.

## Historical material

The original coarse roadmap has been retained in [docs/ROADMAP-LEGACY.md](docs/ROADMAP-LEGACY.md) for provenance; worked binary illustrations and source requirements remain in DESIGN.md. They do not supersede reviewed wire grammar or the numbered requirements above.
