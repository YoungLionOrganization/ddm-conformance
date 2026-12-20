# STD-FIELD-001

Candidate complete-file vector derived from section 9 and the [candidate grammar](https://github.com/YoungLionOrganization/ddm-spec/blob/docs/v0.1.0-reader-bootstrap/BOOTSTRAP-DRAFT.md).

```text
44 44 4D 00 01 00 01 00 01 01 02 01 02 00 2A 00
03 00
01 05 04 00 6E 61 6D 65
02 03 03 00 61 67 65
03 05 05 00 73 63 6F 70 65
03 00
01 03 00 41 6C 69
02 01 00 14
03 04 00 72 65 61 64
```

| ID | Entry offset | Value offset | Expected result |
|---|---:|---:|---|
| 1 | 44 | 47 | STRING("Ali") |
| 2 | 50 | 53 | UINT(20) |
| 3 | 54 | 57 | STRING("read") |

The decoded 61 bytes have SHA-256 `d54a8ea1de85d91fef4804d33976f8bd24c282dc85f999c29ead806919eafce7`.

- STD-FIELD-001-TRUNCATED removes the last byte and retains the field length of four. Opening metadata and requesting field 1 succeeds. Full validation fails at the value starting at offset 57.
- STD-FIELD-001-UTF8 replaces byte 60 with FF. Field 1 still decodes. Full validation fails with invalid UTF-8 at offset 60.
- STD-FIELD-001-TRAILING appends one zero byte. Full validation detects trailing data starting at offset 61.

## Lazy and private mapped access

The first STRING remains readable twice with a 4096-byte cache and no
cache, even if the third value is malformed. The expected cache counters
are one hit, one miss and one entry, or zero hits, two misses and no
entries respectively. Both policies stay within budget. Full validation
must identify the damaged last field.

The private edit controls keep a four-byte slice at 57 after the reader
is destroyed. Growing the document to 62 bytes updates length byte 55 and
appends 21 hex, producing "read!" only in the new file. The old slice
must still contain "read". A 63-byte resize exceeds the edit budget and
an FF terminal byte fails UTF-8 validation. Neither publishes a file.

With mapping enabled, the field adapter requires a mapped reader on
the regular fixture file. With `DDM_ENABLE_MMAP=OFF` it requires buffered
access. In either build it reads the retained bytes only after dropping
the reader. The expected value is identical across backends.

### LazyDDM shared-cache controls

Clear through a copy between two requests for field 1. Both must return
the original three bytes. Expect two misses, zero hits and one final
entry. Separately, warm the field cache with distinct source and cache
contexts. Cancelling the source must reject the second request before
recording a hit, even when the cache context remains active.

With a separate CLOCK cache context limited to two materialized bytes,
the initial three-byte field loads from the source and is cached. The
second request cannot return a three-byte copy under the cache limit.
It must report a resource limit without counting a successful hit.

### Indexed field extents

Use the same registry and authoritative field frames with the optional
in-memory index enabled. Unknown lookup ID 4 and a registered but omitted
ID 3 are both absent. Duplicate or unknown stored IDs, a short final frame
and trailing data reject opening even when requesting ID 1. Malformed
UTF-8 in field 3 is deferred until field 3 is selected.
