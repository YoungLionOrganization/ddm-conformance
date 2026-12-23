# DDM-01-C · Candidate lookup observations

The [behavior table](https://github.com/YoungLionOrganization/ddm-spec/blob/6880a56b77028b51d81ac6149bcf766e240eb381e8eb24e27bc5d9fa004518ba/docs/LAZY-ACCESS.md)
governs this scoped supplement (10.3.1–3). The existing release corpus
keeps its original spec pin and published inputs. The supplement has
no independent approval. CD-014 and spec WD-007/008 remain open.

[Inputs and expected output](../tools/lazy_cases.py) at `60f490e` predate
the implementation run. Inputs reuse hand-authored standard-field,
nested-values, profile-records and blob-chunks vectors with explicit
mutations and a 1.0 container directory. The [adapter](../tools/lazy_adapter.cpp)
at `589e941` opens files and measures physical reads after metadata open.
Columns below give the common expected and actual result for all 19
cases on ddm-core `835610499b65a149958c4670fcc023f30d4d747eada6ba4ca20c6e20b9de8497`.
Positive trailing numbers are exclusive high-water offsets. Zero means
no reads. Error offsets are relative to the document.

```text
LA-early STRING:Ali 50
LA-later invalid_utf8@60
LA-full invalid_utf8@60
LA-list UINT:42 28
LA-overrun truncated_input@33
LA-record UINT:9 36
LA-row UINT:256 41
LA-end absent 0
LA-blob 89 35
LA-empty empty 0
LA-ref STRING:Ali 103
LA-missing invalid_structure
LA-cycle 2-hops
LA-budget resource_limit 0
LA-warm hit 0
LA-evict retained
LA-clear cold
LA-context conflict 0
LA-schema UINT:256
```

The selected list leaf materialized one byte. The cold section required
3 reads totaling 44 bytes. Three hits added zero reads or bytes.
Cold and warm retained and peak charges were all 4,593 bytes on Linux
x86-64 GCC 14. The charge is build-dependent. The schema case reused
the descriptor without reading the file. The retained child and STRING
view survived eviction. These are API observations, separate from
approval of 10.3.4 or release qualification.

## Reproduction from ddm-conformance

Use sibling checkouts at the cited pins. The local run used CMake 4.5.1.

```sh
cmake -S ../ddm-core -B /tmp/build -DDDM_WITH_OPENSSL=ON -DDDM_WITH_ZSTD=ON -DDDM_WITH_DEFLATE=ON
cmake --build /tmp/build -j5
ctest --test-dir /tmp/build --output-on-failure
g++ -std=c++20 -I../ddm-core/include tools/lazy_adapter.cpp /tmp/build/libddm-core.a -lzstd -lcrypto -lz -o /tmp/lazy
python3 -B tools/lazy_cases.py /tmp/lazy
python3 -B tools/lint_corpus.py --self-test
python3 -B tools/test_runner.py
cmake --install /tmp/build --prefix /tmp/pkg
cmake -S tools/adapter -B /tmp/adapter -DCMAKE_PREFIX_PATH=/tmp/pkg
cmake --build /tmp/adapter -j4
python3 -B tools/run_vectors.py --verify-providers --openssl --zstd --deflate \
  --cli /tmp/pkg/bin/ddm-inspect --adapter /tmp/adapter/ddm-conformance-adapter \
  --implementation-revision 835610499b65a149958c4670fcc023f30d4d747eada6ba4ca20c6e20b9de8497 --report /tmp/report.json
```

Core passed 13 tests. Lint passed 74 vectors, 397 cases and 701 assertions.
Runner self-tests passed. The existing adapter passed 397 cases with zero
failures, errors or untested cases in this provider configuration.

For the negative control the temporary runner exited 1, expected UINT 43
and reported observed UINT 42 with the same bound 28.

```sh
d=$(mktemp -d)
mkdir "$d/tools"
cp tools/lazy_cases.py "$d/tools"
ln -s "$PWD/fixtures" "$d/fixtures"
sed -i 's/LA-list UINT:42/LA-list UINT:43/' "$d/tools/lazy_cases.py"
python3 "$d/tools/lazy_cases.py" /tmp/lazy
```

### Automated build (DDM-02-C)

After installing core, configure the adapter above with
`-DDDM_LAZY_CASES=ON` and run
`python3 -B tools/lazy_cases.py /tmp/adapter/ddm-lazy-adapter`.
Run separately in both provider configurations. These 19 observations
remain outside the 397-case release audit.
