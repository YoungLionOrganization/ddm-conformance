# DDM-03-C · BlobDDM range observations

[1.1 behavior and positions](https://github.com/YoungLionOrganization/ddm-spec/blob/a8440b765fada0fb4377f14ec1df633e4f9e4cf06c713abbc0fb1563e80a793c/docs/BLOB-RANGES.md)
govern the candidate checks. See [Linux provider results](DDM-03-linux.json)
and [disabled results](DDM-03-disabled.json) for exact Core and corpus revisions.
The initial literal oracle at a6a239b predates Core changes. b4d0c6d adds
the forward and cap probes. All values come from [independent definitions](../tools/blob_cases.py)
and existing fixture bytes. The [probe](../tools/blob_adapter.cpp) links
the installed public library. There is no new profile approval. WD-029,
general authenticated placement coverage and the codec freeze remain open.

## Reproduce on Linux

Check out the report revisions side by side. Use a sparse filesystem for
the optional large run. Run from ddm-conformance.

```bash
set -eu
python3 tools/lint_corpus.py --self-test
python3 -B tools/test_runner.py
python3 tools/sync_roadmap_refs.py --check
for config in disabled enabled; do
  dir=$(mktemp -d)
  options=(-DDDM_ENABLE_MMAP=OFF)
  flags=()
  if [ "$config" = enabled ]; then
    options=(-DDDM_WITH_OPENSSL=ON -DDDM_WITH_ZSTD=ON -DDDM_WITH_DEFLATE=ON)
    flags=(--openssl --zstd --deflate)
  fi
  cmake -S ../ddm-core -B "$dir/build" -DCMAKE_BUILD_TYPE=Release "${options[@]}"
  cmake --build "$dir/build" -j4
  ctest --test-dir "$dir/build" --output-on-failure
  cmake --install "$dir/build" --prefix "$dir/pkg"
  cmake -S tools/adapter -B "$dir/test" -DCMAKE_BUILD_TYPE=Release -DCMAKE_PREFIX_PATH="$dir/pkg" -DDDM_BLOB_CASES=ON
  cmake --build "$dir/test" --target ddm-blob-adapter
  python3 -B tools/blob_cases.py "$dir/test/ddm-blob-adapter" "$(git -C ../ddm-core rev-parse HEAD)" "$(git rev-parse HEAD)" "$dir/report.json" --large "${flags[@]}"
done
```

Both configurations passed 35 cases each at 1 and 4 requested workers.
Core also passed 13 CTests per configuration and the independent 19 lazy
and 19 mapped observations per applicable mode. LZ4 was unavailable locally.
The all-provider CI variant adds `-DDDM_WITH_LZ4=ON` and `--lz4`.
Portable runs omit `--large` for 31 cases. Existing 397 cases and the
legacy corpus spec pin remain separate. Corpus lint and runner self-tests passed.

B-order delays the first payload read until verification of the second,
with a five-second failure bound. B-index measures cold/warm raw LazyReader
calls. The sparse generator uses seven repeating sentinel patterns, checked
positions, 4097 chunks, an 8 MiB live reader cap and a 64 MiB disk ceiling.
The temporary directory closes on both success and mismatch.

For the negative control copy tools and fixtures into a temporary directory,
change only the last byte of the B-cross expectation from z to Z and run
the copied runner against the disabled adapter with a fresh report path.
Observed exit 1 at workers=1, expected 89123456789xyZ, observed
89123456789xyz, no report created.
