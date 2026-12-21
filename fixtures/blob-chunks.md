# 1.1 BlobDDM raw chunk vector

```text
44 44 4D 00 01 01 10 00 01 01 01 01 01 01 11 00
00 0A 02
00 09 09 83 92 06 E3 31 32 33 34 35 36 37 38 39
00 09 09 83 92 06 E3 31 32 33 34 35 36 37 38 39
```

Both chunks contain the CRC32C standard check text "123456789". The
logical size is 18 bytes. A range of four bytes beginning at logical
offset seven is "8912". Altering the last stored byte invalidates only
the second chunk's checksum. Opening and reading the first chunk still
succeed. Full validation detects the invalid chunk.

## Single framed Zstd chunk

```text
44 44 4D 00 01 01 10 00 01 01 01 01 01 01 11 00
00 0A 01
01 12 09 3B CB 79 0D
28 B5 2F FD 20 09 49 00 00 31 32 33 34 35 36 37 38 39
```

This independently encoded Zstd frame stores the nine bytes "123456789".
The chunk CRC covers the full eighteen-byte frame. With the Zstd provider
enabled, reading logical bytes [2, 5) returns "345". With the provider
disabled, opening still exposes the logical length and reading returns
a provider-unavailable error. Corrupting the frame yields an integrity
error on either build.

Both byte-buffer and stream writers use two nine-byte chunks. The first
has a 51-byte output limit, then 50 bytes for the denial case. The stream
writer declares 18 logical bytes and uses a chunk size of nine. Neither
writer takes any encoded bytes as input. Raw chunks are exempt from
decompression limits. Each compressed provider control sets the per-chunk
cap to eight, or declares a logical size one byte above the stored extent
with a 1:1 ratio cap. Both limits apply before provider invocation.

## Candidate mode 10 file edits

The controls use two nine-byte chunks and a nine-byte limit on new
chunks. At logical offset seven, replacing five bytes with XYZ leaves
`1234567XY` and `Z456789`. Appending XYZ adds a three-byte chunk and
requires 61 file bytes. A 60-byte budget must fail. Truncating to eight
bytes keeps `12345678`. Removing both original chunks leaves a zero
count. Each expected raw frame has independently calculated CRC32C.

The source must remain byte-identical. A bad final checksum prevents
even a truncation that removes that chunk. A mode 13 source must reject
this API without creating an output. These are candidate Core API
behaviors under the existing grammar. They confer no authority to reuse
authenticated frames or keys.

### Whole-chunk coordinates

The raw pair supports appending a third frame and removing or replacing
the second frame. The new frame is the same raw XYZ frame as in the
logical splice cases. Removing UINT64_MAX chunks from index 1 must fail
without publication. Inserting XYZ at index 1 of the single Zstd fixture
changes its count to two and preserves the complete first frame. Without
Zstd the reader cannot validate the original, so publication must fail.

### Mixed raw and Zstd frames

Replace either of the identical raw frames in the two-chunk vector with
the independently encoded Zstd frame above. Replacing chunk 1 with XYZ
must leave chunk 0 byte-identical in both orders. The cross-boundary edit
at offset seven has the same raw output as for the original pair. Even
deleting the only compressed frame requires validation of that frame.
Without the provider these operations must leave no output.

Appending 254 one-byte raw chunks to the original pair would require a
count of 256. The one-byte count width cannot grow during this operation.
Expect a resource limit before publication.

BLOB-VISIT-CHUNKS delivers the two nine-byte plaintext chunks in order.
Replacing byte 50 with zero must suppress the second callback and report
a checksum failure unless the caller stopped after chunk zero.
