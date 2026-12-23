# DDM-02-C · Mapped access observations

The [independent definitions](../tools/mapped_cases.py) started at
`01706b9` before the core window implementation. They apply
[DDM-02-S](https://github.com/YoungLionOrganization/ddm-spec/blob/66379ee/docs/MAPPED-ACCESS.md)
to the 1.1 feature envelope vector and a generated sparse Standard file.
The [adapter](../tools/mapped_adapter.cpp) links installed core only.
The sets are 397 release-corpus candidates, 19 DDM-01 observations and
19 DDM-02 observations per mode. No independent approval is asserted.

## Reproduce

From this repository, check out core `6df3a1a` alongside corpus `075b2ba`.
The latter contains the same adapter and runner as the CI pin `1de3938`.
Use a fresh build directory and installation per configuration.

```sh
cmake -S ../ddm-core -B /tmp/build -DDDM_WITH_OPENSSL=ON -DDDM_WITH_ZSTD=ON -DDDM_WITH_DEFLATE=ON
cmake --build /tmp/build -j5
ctest --test-dir /tmp/build --output-on-failure
cmake --install /tmp/build --prefix /tmp/pkg
cmake -S tools/adapter -B /tmp/adapter -DCMAKE_PREFIX_PATH=/tmp/pkg -DDDM_LAZY_CASES=ON -DDDM_MAPPED_CASES=ON
cmake --build /tmp/adapter -j3
core=$(git -C ../ddm-core rev-parse HEAD)
corpus=$(git rev-parse HEAD)
python3 -B tools/lazy_cases.py /tmp/adapter/ddm-lazy-adapter
python3 -B tools/mapped_cases.py /tmp/adapter/ddm-mapped-adapter "$core" "$corpus" /tmp/mapped.json
python3 -B ../ddm-runtime/tools/check_mapped_boundary.py /tmp/mapped.json "$core" "$corpus"
python3 -B tools/run_vectors.py --verify-providers --openssl --zstd --deflate \
  --cli /tmp/pkg/bin/ddm-inspect --adapter /tmp/adapter/ddm-conformance-adapter \
  --implementation-revision "$core" --report /tmp/report.json
python3 -B tools/lint_corpus.py --self-test
python3 -B tools/test_runner.py
python3 tools/sync_roadmap_refs.py --check
```

For the second local run replace provider options with
`-DDDM_ENABLE_MMAP=OFF` and remove the three provider flags from run_vectors.
Linux GCC 14 passed 13 CTests per build, both sets of 397, all 19 lazy
observations and both modes of the mapped oracle per build. Lint reported
74 vectors, 397 cases and 701 assertions. Mock runner tests passed.
The [CI run](https://github.com/YoungLionOrganization/ddm-core/actions/runs/51419362020)
also enables LZ4 in the provider job.

## Results

The 4,294,967,314-byte sparse file used 65,536-byte windows. The mapped
path needed one two-byte buffered read across a boundary and retained
65,554 bytes at peak. Forced buffering and compiled-out mapping each
needed 12 reads totaling 99 bytes and peaked at 18 retained bytes.
The final byte took 0/0 cold/warm buffered reads when mapped and 1/1
when buffered. Counts exclude direct mapped loads. The fixture caps
reads at 32, bytes at 256 and peak retained and live allocations at
131,072 bytes each. Linux also injects mmap failure via the linker.
Other enabled hosts exercise mapping denial via the retained limit.
With mapping compiled out only the fallback is exercised.

Each output matched EXPECTED, including the M-types 65-bit UINT and
negative zero, M-old AA BB and M-new CC BB. M-race produced one winner.
M-conditional detected an in-place mutation of unchanged size and timestamp.
Windows expects unsupported_feature for both conditional cases. The
published tree contained only the untouched fixture and sparse file at
the end of each mode. Runtime received a versioned JSON document with
the full build pins, source bytes and both result maps.

For the failing control, in a temporary tree copy tools/lazy_cases.py and
tools/mapped_cases.py, link fixtures, change only the M-old expectation
from aabb to ccbb and rerun the latter command against the same binary.
The runner exited 1 reporting actual aabb. Altering the corresponding
report value also caused the runtime check to reject it. The DDM-01
negative control in [DDM-01.md](DDM-01.md) still rejects UINT 43.
