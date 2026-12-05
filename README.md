# ddm-conformance

This repository defines the implementation-independent evidence for DDM reader, writer and interoperability claims. The first reader claim covers every required layout in StandardDDM, SchemaDDM and PackedDDM. Each profile needs its own result. The specification owns the grammar, identifier assignments and compatibility rules.

The current deliverable is documentation. The binary examples illustrate the draft. This repository has yet to publish a runnable suite, an approved fixture release or implementation test results.

| Document | What to look up |
| --- | --- |
| [Component roadmap](ROADMAP.md) | Layout coverage, fixture review, compatibility checks and release criteria |
| [Design](DESIGN.md) | Worked binary examples, invariants, expected errors and evidence design |
| [Contribution rules](AGENTS.md) | How to review, verify and commit changes |
| [Program roadmap](https://github.com/YoungLionOrganization/ddm-spec/blob/main/ROADMAP-PROGRAM.md) | Dependencies and milestones across DDM repositories |
| [Specification decisions](https://github.com/YoungLionOrganization/ddm-spec/blob/main/DECISIONS.md) | Approved reader scope and open framing, identifier and writer decisions |


## Independent C++ API checks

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
