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
