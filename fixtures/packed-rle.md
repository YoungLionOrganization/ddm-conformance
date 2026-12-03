# 1.1 PackedDDM RLE vector

```text
44 44 4D 00 01 01 03 00 01 01 02 01 02 01 12 00 00 00
07 05 00 03 02 00
03 00 01 00 2A
02 00 02 00 00 01
```

This sequence contains UINT(42) three times and UINT(256) twice. Index 2
reads the payload at offset 28. Index 3 reads the value at offset 33.
Changing the repeat count at offset 24 from three to zero invalidates
the first run. Increasing the count at offset 29 from two to three makes
the run counts exceed the five declared items. Truncating the last byte
leaves the second run payload incomplete.
