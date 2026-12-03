# 1.1 PackedDDM bit-packed UINT vector

```text
44 44 4D 00 01 01 03 00 01 01 02 01 02 01 12 00 00 00
08 04 00 03 03 D1 09
```

The four three-bit values are 1, 2, 7 and 4. Index 2 starts at bit 6 and
crosses the byte boundary. The final high nibble is padding. Setting
bit 7 of the last byte invalidates the document. Truncating the last
byte leaves fewer than the required twelve bits.
