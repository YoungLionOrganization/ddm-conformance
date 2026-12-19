# BlobDDM framed codec vectors

Both resources contain the nine ASCII bytes `123456789`. The one-chunk
header uses one-byte widths. The LZ4 example is a single frame with an
uncompressed frame block and an end marker. The DEFLATE sample was
produced independently using Python's zlib library. CRC32C is computed
over the stored frame using polynomial 0x82F63B78 in reflected form.

## LZ4

```text
44 44 4D 00 01 01 10 00 01 01 01 01 01 01 11 00 00 0A 01
02 18 09 44 6F F0 8E
04 22 4D 18 60 40 82 09 00 00 80 31 32 33 34 35 36 37 38 39 00 00 00 00
```

## DEFLATE

```text
44 44 4D 00 01 01 10 00 01 01 01 01 01 01 11 00 00 0A 01
03 11 09 F9 F8 9A F4
78 9C 33 34 32 36 31 35 33 B7 B0 04 00 09 1E 01 DE
```

## Full consumption controls

For each of LZ4, DEFLATE and Zstandard (in blob-chunks.md), the variants
append 00, concatenate two frames, remove the final byte, or declare
ten bytes of logical output. Concatenation declares 18 bytes, so the
decoded size alone would be plausible. Each stored extent carries a
newly calculated CRC32C over exactly its bytes. Even a one-byte logical
read must reject an invalid frame. A build lacking that provider reports
provider unavailability after the checksum passes.
