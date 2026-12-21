# DDM delivery plan from the conformance side

Follow the [program phases](https://github.com/YoungLionOrganization/ddm-spec/blob/6ee6a83536ce1166ea8e9d230741237d19c64c8a130e106c943dff029051ba7d/ROADMAP-PROGRAM.md).
The [roadmap](../ROADMAP.md) owns requirement status. Each row below describes
the evidence needed to move forward. A local candidate run cannot approve a fixture.

| Program phase | Work and dependencies | Exit evidence |
| --- | --- | --- |
| 1. Specification | Spec and conformance map approved framing and error rules to cases (1–4). Start with runner 3.1.7 so conditional gaps are visible. | An independent offset worksheet covers a complete file and unknown-feature rejection. Each required operation has a case or a recorded gap. |
| 2. Binary Core | Exercise the public API and CLI against the same pinned inputs (4–6). | Compare typed results and consumed lengths for wide integers, empty and missing values, and truncated nested data. |
| 3–4. Profiles and encoding | Track Standard, Schema, Packed and mixed Container per layout (6–9). Defer dependent layouts until their encoding rules are reviewed. | Independent positive and negative vectors per required layout, including block boundaries and disabled providers. |
| 5. Storage | Check storage and access profiles (10) against approved identity and integrity rules before DB integration. | Compare lazy, mapped and materialized values and record lifetime and corruption outcomes. |
| 6–7. Database and transactions | DB supplies stable RecordID and durability contracts (15). Replay deterministic write and crash schedules. | Verify recovered records against the acknowledged transaction set at each flush boundary. |
| 8–9. Queries and engines | Compare DB plans with a reference scan, then extend to approved engines (11, 15). | Preserve typed results across plans and demonstrate rejection of unsupported mutations before side effects. |
| 10. Runtime | Separate reference inspection from resolution, verification and authorized calls (15). | Record zero host calls during inspection and denial, plus bounded execution for allowed calls. |
| 11. Stabilization | Run compatibility, resource and release checks (12–14) throughout development and repeat on frozen revisions. | Publish only after independent review, complete required results and an approved release decision. |

## First iteration · 3.1.7

1. Preserve the manifest position and mismatch reason for every excluded
   assertion. Keep missing executables visible and fail an empty selection.
2. Reconcile each report with the manifest across all 16 provider flag
   combinations. Separate synthetic selection tests from real build evidence.
3. Agree on a capability handshake with Core under [CD-007](OPEN-DECISIONS.md).
   Compare declared flags with both binaries before accepting a build matrix.
4. Pin the spec, corpus, implementation and executable hashes for each run.
   Record unresolved capability gaps and independent review under CD-003,
   CD-007 and CD-008 before closing 3.1.7.

### Iteration checkpoint

The [local runs](PROVIDER-RUNS.md#verified-provider-selection--cd-007)
cover steps 1–2 and exercise a candidate handshake for step 3. Core CI
now requests verification for both provider configurations. The next
evidence for step 4 is an independent review of the capability contract
and the expected provider outcomes. Keep 3.1.7 open until that review and
the required build matrix are recorded.

## Implementation checkpoints and next work

1. Core `a60a90e` and the [Standard writer worksheet](../fixtures/standard-writer.md)
   exercise modes 0–5 and one-pass reads for modes 0–4. Both local provider
   builds passed 238 cases each. The combined audit covered 457 assertions.
   This includes [Schema writer boundaries](../fixtures/schema-writer.md),
   row and field edits and FLOAT cases. Independent review remains open.
2. Bind the release check to the corpus revision used in CI. Demonstrate
   rejection of mismatched evidence and preserve the candidate-only path.
   Obtain independent review of both provider outcomes before any release.
3. Expand profile coverage with bounded random access and malformed tails.
   Compare repeated reads against sequential results under explicit memory
   limits. Then exercise migration preflight with unchanged source bytes
   on rejected conversions. Keep format-dependent changes behind decisions
   in the specification.
4. Before moving to storage and DB integration, repeat the matrix on frozen
   revisions, document unsupported operations and check that incomplete
   evidence still blocks publication.

### Second checkpoint and priorities

Core `97e9d45` with corpus `b238630` passed 254 scenarios in each
provider configuration. The combined audit exercised 487 distinct
assertions. Milestones since the previous checkpoint include sparse
list access, migration previews, field relations, explicit Packed UINT
layouts and streaming mixed-container construction and replacement.
Core now checks both revision pins before accepting reviewed evidence.
The CI audit reconciles provider observations. A successful candidate
audit still requires independent review before release.

1. Verify the combined CI job on main, check installed consumers and keep
   matrix failures visible. Resolve provider or platform regressions first.
2. Add independent operations for schema constraints, list conversion and
   replacement of reference-bearing children. Prioritize rejected changes
   that must preserve the destination and all unrelated bytes.
3. Expand the storage controls to verify failures after partial progress
   for deltas, block restoration and mapped edits. Compare observed file
   contents as well as returned error codes. Retain separate provider
   results for enabled and unavailable transforms.
4. Reconcile the nine-profile operation matrix with the specification.
   Keep unreviewed cases, unsupported layouts and pending identity decisions
   explicit before advancing database and runtime integration.

### Storage and evidence checkpoint (10.1.1, 10.2.1, 14.1.3)

The layout matrix at `84bf148` exposed missing direct reads of DDMB and
missing DeltaDDM API evidence. `81cd200` adds independent block store
restoration, including late failures. `8839c2c` covers exact edits,
same-coordinate insertions and overlap. With post-operation input checks
on Core `97e9d45`, both local builds passed 279 cases and the combined
audit covered 521 assertions. These are candidate results.

Next verify duplicate block reuse, chained delta rejection and conversion
of typed empty or all-NULL sequences. Require unchanged source bytes after
each operation. Independent review and decisions on persistent catalogs
remain open.

### Conversion and replay checkpoint

On Core `ca2343b`, both local configurations passed 298 cases with 553
distinct assertions across 72 candidate vectors. Empty and all-NULL
controls at `ab03792` preserve declared types. `9cef575` checks exact
buffered and streaming delta bytes and rejects reordered, repeated and
corrupted chains. The block replay checks eight unique files across 25
references and verifies the unbalanced Merkle tree. Next cover version
skew and profile-specific review evidence. No independent sign-off is
implied by this checkpoint.

### Access checkpoint (10.3.1, 10.4.1–3)

At Core `3b75e20` the 316 cases passed with mapping disabled, with
mapping enabled and with all optional providers enabled. The combined
audit covered 583 assertions. The 1.0 field fixture now distinguishes
successful early access from late validation errors in both access
profiles. Private edits exercise retained slices and publication failure.
Next check transformed views and bounded cache eviction, including
cancellation. The candidate suite does not establish platform-wide
mapping support or an independent implementation review.

### BlobDDM range edits (10.5.4)

At Core `8f530da`, all 351 cases passed with mapping disabled, with
mapping enabled and with all optional providers enabled on Linux.
The combined audit covered 631 distinct assertions. Independent mode 10
fixtures check exact bytes after edits and rejection of corrupt inputs.
Mode 13 mutation stays blocked pending WD-029. Next exercise chunk-index
edits and preservation of untouched compressed frames.

### Whole-chunk operations (10.5.4.1)

Core `faca34f` passed 356 scenarios in each Linux configuration above,
covering 637 distinct assertions. The Zstd insertion case requires an
unchanged first frame with the provider enabled and no output with the
provider disabled. Next check multi-frame mixed codecs and the count
width ceiling. WD-029 still blocks authenticated mutation.

### Mixed BlobDDM edits (10.5.4)

At Core `6af6cf8`, 360 cases passed on all three Linux configurations.
The audit covered 644 distinct assertions. Both raw/Zstd orderings, a
cross-codec replacement, missing provider rejection and count-width
exhaustion now have independent checks. Next cover lazy invalidation and
cancellation across a shared reader and keep approval status separate.

### LazyDDM invalidation (10.3.5)

At Core `9ac8914`, all three Linux configurations passed 362 cases with
646 distinct assertions. Clearing a shared cache forces a fresh lookup
while retaining metrics. Cancelling the source prevents reuse through a
different cache context. Next exercise owning-copy limits and repeated
authenticated range reads with a changing key provider.

### LazyDDM copy and access budgets (10.3.3)

Core `8cce012` passed 364 scenarios in all three Linux configurations,
with 649 distinct assertions. Warm field copies respect the materialized
byte cap. Authenticated reads recheck the resolver under default options.
Next compare indexed field framing with selective validation, including
late errors and duplicate IDs. All vectors remain candidates.

### StandardDDM field index (6.1.9)

Core `2845af1` passed 371 cases in all three Linux configurations,
covering 659 distinct assertions. Indexed fields preserve absence and
selective value validation. A later duplicate, unknown ID, truncation or
trailing byte prevents an earlier indexed lookup. Next cover streaming
BYTES fields, including short input and nonseekable output.

### StandardDDM BYTES streams (6.1.8)

Core `8886fec` passed 376 cases across each of the three Linux builds,
covering 666 assertions. The new 42-byte vector checks the exact writer
result, a short source, a short output cap and bounded field copies.
Next check whole-frame traversal on forward-only inputs and relocation of
multiple overflow values in a single schema record.

### Forward fields and overflow relocation (6.1.8.2, 7.1.7.3)

At Core `aefb5f6`, the default Linux build passed 383 scenarios. The
adapter exercises late errors after a forward selection and byte-exact
relocation of two overflow values without changing the second record.
The matrix now distinguishes direct reads and writes from edits.

On a busy build host the runner's one-second test override timed out
ordinary mock commands. With the standard ten-second deadline, only the
intentional hang timed out. The runner self-tests passed. Next cross-check
indexed row boundaries and repeat the combined provider audit.

### Candidate audit provenance (14.1.2, 14.1.4)

The audit now compares the runner digest and integer timeout with this
checkout and requires both coverage tables. Runner self-tests mutate or
remove those fields from a passing mock report. Use the matching checkout
for earlier reports. These checks establish internal consistency only.
Independent review, build provenance and approved fixtures remain open.

### Writer output bounds (13.2.4)

Exact-output checks limit reads to the expected extent plus one probe
byte. Raw authenticated frames use the fixture chunk lengths and maximum
legal width for framing. Tests cover exact and short files, oversize
rejection before opening, symbolic links and dangling output paths.
Existing snapshot rollback cases still reuse the previous output.
Next verify the bounded reads against the installed provider builds.

### Assertion schema (2.1.5)

CI passed the runner provenance controls at `84c7c3b`. The manifest
linter now rejects duplicate JSON keys, unknown assertion fields, null
provider predicates, conflicting diagnostics and invalid output checks.
It checks authenticated writer expectations against the declared chunk
sizes before execution. Negative tests use synthetic manifests only.
Next cover unknown fields on vectors, cases and mutation records.

### Vector and case schema (2.1.5)

The v1 linter now requires the runner's four manifest fields, known
profile and version names, exact vector and auxiliary keys, and rejects
unknown case fields. Fixture sources must be single file names. New
negative tests also cover the existing exact mutation-key check.

The first two-frame size test at `91faa7c` expected 171 bytes. The
correct bound is 57 + 2 × 49 + 8 = 163 bytes. Commit `4716049`
corrected the test without changing the reader. Next align direct
runner validation with the manifest linter.

### Shared manifest loading (2.1.5, 14.1.2)

The runner and auditor now consume the linter's checked case bytes and
auxiliary files. The manifest digest covers the same bytes that were
parsed. Reports also identify the validator by SHA-256. Audit tests
drop or alter this digest. The incomplete provider test now requires a
load error instead of an execution report with an empty operation list.
Next verify all installed adapters with this runner and retain the
matching tool revision for each historical report.

### Reproducible candidate inputs (2.1.9)

The exporter packages 383 case inputs and 37 auxiliary inputs at the
current manifest revision. The runner self-test compares every member,
index digest and length with the validated corpus. It checks repeatability,
refusal to overwrite, truncation, extension and same-size corruption.
Next check reproducibility on independent hosts. Exported inputs remain
candidates and no release has been published.

### Portable input packages (2.1.9, 14.1.8)

Linux computes the archive digest with sha256sum after verification.
Windows and macOS build their own packages and compare to that value.
Git checks out the manifest and Python sources with LF endings on all
three platforms. These jobs compare fixture artifacts, not Core behavior.
Next compare the observed CI digests before closing the export task.

### Dictionary repack bytes (13.2.4)

`PCK-DICTIONARY-REPACK` now checks all 36 output bytes alongside the
three CLI element results. The worksheet derives offsets from payload
lengths and the self-test reconciles the literal file and mutation list.
This changes the manifest digest and package index, but not the input
bytes or assertion count. Retain `9aba5ee` for the earlier expectations.
Next run the new output comparison against the installed Core CLI.

### Portable package evidence (2.1.9)

The three runners (Ubuntu 24.04, macOS 15, Windows 2025) produced the
same input archive at each revision. No Core binary or providers were
used. The spec pin is `54794b8c401d15a8049cd33d59e1c215915940d66041fa10e52fe4c601215eaf`.

| Corpus and exporter | Archive SHA-256 |
| --- | --- |
| [9aba5ee](https://github.com/YoungLionOrganization/ddm-conformance/actions/runs/50835040797) | `ab7865de93c92d6ba93297b9aa2ff94f593eedc69573071b0eefdbe7deb40ead` |
| [c16271e](https://github.com/YoungLionOrganization/ddm-conformance/actions/runs/50835432771) | `54921d1bfa7c35c7dd16fbcd66ae00ce073875e7a804956ed104b6134558057f` |

The second run includes the new `PCK-DICTIONARY-REPACK` expectation
in the manifest digest. The observed result covers the export and
worksheet checks only. Independent implementation evidence remains open.

### Bounded command output (3.1.9)

Probe and operation capture now share one deadline and separate stream
limits. Tests cover exact capacity on both pipes, either stream one byte
over, invalid UTF-8, timeout and altered report limits. Next cover
descendant cleanup, temporary storage limits and process memory isolation.

### Safe report destinations (3.1.10)

Before launching either tool the runner checks the matrix and JSON paths
against each other, both executables, the validator, runner, manifest
and primary and auxiliary sources. Each result is staged separately in
the target directory. Tests cover hard links, dangling links, duplicate
paths, failed replacement and an actual rendered matrix. The linter
also rejects symbolic manifest and fixture files, including aliases
inside the same directory, and requires an ID on each untested case.
Next verify command identity across a full run and test descendant
cleanup on resource errors.

### Indexed SchemaDDM and StandardDDM field validation (10.3.4.3, 6.1.8)

Core `08c7d27` passed 386 cases in each Linux installation (default,
mapping disabled, OpenSSL with Deflate, Zstd and LZ4). The combined
audit covered all 685 assertions. SCH-INDEX-REVERSE, SCH-INDEX-SHORT
and SCH-INDEX-LATE distinguish valid reverse reads, incomplete frames
and deferred payload errors. Both direct Standard field validations
and the complete Packed dictionary output comparison passed.

The input ZIP exported and verified locally with SHA-256
`3a26a31f856f3dd00bcac91e38ca6b41b63b235757bac460e0aeef20808a43d3`.
Next check sequential field and row visitors and cancellation. These
results use the Core adapter and do not confer independent approval.

### Field and record callbacks (10.3.4.1)

Core `ab018b5` passed all 390 cases on Linux with providers off, with
mapping off and with all four providers enabled. The combined audit
covered 691 assertions. STD-VISIT-DUPLICATE and SCH-VISIT-LATE check
both stopping at a valid prefix and reporting a later error. A failing
row cannot publish a partial callback. Next exercise map, section and
verified chunk traversal. All fixtures retain candidate status.

### Map, Container and chunk callbacks (10.3.4.2)

At Core `f901cf9` each Linux build passed 396 cases and the three reports
covered 699 distinct assertions. STD-VISIT-MAP-PAIR compares both key
and value bytes. CNT-VISIT-LATE and BLOB-VISIT-LATE require a valid
prefix and reject the next child or chunk. The complete directory
includes the opaque optional section. Next test whole-chunk cache
authorization after key withdrawal.

### Whole-chunk authorization (10.3.3.4)

The local key-withdrawal test failed before the fix at `c20aff6`.
With that fix, LAZY-CHUNK-RECHECK and LAZY-BLOB-RECHECK exercise the
whole chunk and range paths independently. Both report key_unavailable
after withdrawal on the enabled build. The two disabled-provider builds
return provider_unavailable on the initial read. Three Linux runs passed
397/397 cases each. Combined coverage reached 701 distinct assertions.
Next test on-demand section and reference access across reader contexts.
