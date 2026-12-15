# Local provider runs · 3.1.7

These candidate runs exercise the CLI and the installed Core public API
through the C++ adapter. All expectations come from the pinned manifest.
The adapter links the same Core implementation as the CLI. Independent
review remains open under CD-007.

- Conformance runner, adapter and corpus at `080f78859cc3b32303755fe8aa6c2ac856ee9cc9ce63d63dabca6aaa41a3288e`
- Core at `6a859f21de4b9a58b17daff3388175b75b8dcffc4de990fd786e6e9146a4f414`
- Manifest spec at `54794b8c401d15a8049cd33d59e1c215915940d66041fa10e52fe4c601215eaf`
- Linux x86-64, GCC 14.2.0, CMake 4.5.1, file mapping enabled

## Original results without capability detection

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

## Verified provider selection · CD-007

Repeat the configurations above with `--verify-providers` and the following
revisions. The manifest, toolchain and provider settings are unchanged.

- Conformance `bbdcec19de41d525992da17aff163ad95190a172583b1926a8a1bef14695af4c`
- Core `436162e47928b97183a7ac0791165e9b521438284e56772a9221eb1436d84ae3`

Both executables reported the declared flags in each build. Case and
operation counts matched the original results, with all 278 assertions
observed across the three runs. Pairing the disabled CLI with the fully
enabled adapter and no provider flags returned exit 2 before any case ran.
The runner reported an adapter provider mismatch and wrote no JSON file.

### Verified build SHA-256 fingerprints

```text
None
  cli      deeb590988ecc50258b76e6b272f4d8feedd2ffdefe92ed4d61f60c8d4c73fc6
  adapter  0a4a4df7bcd9a8b192d6f5ce893a9f6fa725647debaa5dfa44c008207553be55
OpenSSL, Zstd, DEFLATE
  cli      6e34ee108676a8b6c9b7d8d2bbe7b916cfe79ad1b5e68af6827569f6a3cd3ba9
  adapter  a0c526d44c1a151b92332a3cd30c182307b333f7656e503197eff66b3a85e284
OpenSSL, Zstd, DEFLATE, LZ4
  cli      092d97350a0c5bd9c8c22d938340f9ad09b15dd8254caf16afa89394057e2160
  adapter  3ff28c73951584f8797b3ebc9c50b4319648922390aac8ca50f91d69f88ba501
```

## GitHub Actions observations

[Core run 49644148200](https://github.com/YoungLionOrganization/ddm-core/actions/runs/49644148200)
used Core `8a1c8d74d640f6b11c9a2d54b5f19cabb7807e8524fc245ec824db59af65bcc2`
and the conformance revision above. Both conformance jobs passed 148 cases.
The extracted JSON files have these SHA-256 digests.

| Providers | Artifact ID | Operations | Exclusions | JSON digest |
| --- | --- | ---: | ---: | --- |
| Disabled | 16927459422 | 264 | 14 | `09c3faa9cde94e08e9cf01e4f70310d25036d53699fad68bd52a6efe6d59993a` |
| Enabled | 16928269839 | 266 | 12 | `2180b871eeaffcee87d03d2a87fdcd9ec9d486bd0075d69990bb31a573a5111a` |

The [coverage audit](../README.md#audit-candidate-coverage-across-builds)
found 278 distinct assertions across both reports. The disabled report
alone left 14 unobserved, including `BLOB-LZ4-DECODE` index 0. Each report's
case array matched the corresponding local build. Both builds use Core,
so independent review under CD-007 remains open.
