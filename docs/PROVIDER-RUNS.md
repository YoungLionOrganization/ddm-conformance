# Local provider runs · 3.1.7

These candidate runs exercise the CLI and the installed Core public API
through the C++ adapter. All expectations come from the pinned manifest.
The adapter links the same Core implementation as the CLI. Independent
review and binary capability detection remain open under CD-007.

- Conformance runner, adapter and corpus at `080f78859cc3b32303755fe8aa6c2ac856ee9cc9ce63d63dabca6aaa41a3288e`
- Core at `6a859f21de4b9a58b17daff3388175b75b8dcffc4de990fd786e6e9146a4f414`
- Manifest spec at `54794b8c401d15a8049cd33d59e1c215915940d66041fa10e52fe4c601215eaf`
- Linux x86-64, GCC 14.2.0, CMake 4.5.1, file mapping enabled

## Results

| Enabled providers | Cases passed | Operations passed | Excluded assertions |
| --- | ---: | ---: | ---: |
| None | 148 | 264 | 14 |
| OpenSSL, Zstd, DEFLATE | 148 | 266 | 12 |
| OpenSSL, Zstd, DEFLATE, LZ4 | 148 | 266 | 12 |

All 278 distinct assertions ran successfully at least once across these
three builds. Each run had zero FAIL, ERROR and NOT_TESTED cases. The
remaining 13 build combinations were only tested for selection logic.

### SHA-256 fingerprints

```text
Manifest 3065b74ad8fcf62ff438c52d4b658114cb1899e449599713f840a6e89802d72e
None
  CLI      0c251f5b3d1226a16eeafafd73126a3bed2b9d9eb10ee2ad9d9eeef170d61863
  Adapter  83f69ada185b30ea7cb95804f38ea27c4b51283fc04bad8be517136b18e0fe04
OpenSSL, Zstd, DEFLATE
  CLI      7d76a027d58b7d63a097b3a1b0c0542581f4ccd630cf3f040e305ef12f898822
  Adapter  42b9d78b4bd7976f395d73fb16648a692747f5249a7da528102ae7913d9cd401
OpenSSL, Zstd, DEFLATE, LZ4
  CLI      ee91c88bdd89fef18d99286a612d9f323ab1531d80827aa11acf8e4edfb944c8
  Adapter  58c613bfeffa5b2a5d9a773f761a6cfa5e93e9819b0b766306196f44241d9351
```

## Reproduction

Use separate build and install directories per configuration. Set
`DDM_BUILD_TESTS=OFF` and `DDM_ENABLE_MMAP=ON` for Core. Enable only the
listed providers with `DDM_WITH_<NAME>=ON`. Build the adapter against each
installation as described in the [README](../README.md). Pass the matching
lowercase flags to the runner along with `--implementation-revision` and
`--report`. For LZ4 this run used Debian liblz4-dev 1.10.0-4 headers and
the system liblz4.so.1 of the same version.

For every case, check that operations and exclusions together cover the
manifest assertion indices exactly once. Compare each operation with the
original expectation and check each exclusion against the declared flags.
Count distinct assertions across runs by case ID and index within this
manifest. The 16 combinations in `python3 -B tools/test_runner.py` exercise
selection without executing Core.
