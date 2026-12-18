# Packed UINT writer choices

Encode [1, 1, 256, 7] with a 17-byte header and one-byte metadata.
The shared mode, count and type add three bytes. Each control uses the
same values and a different requested layout. A limit one byte below
the chosen extent must fail even when another layout would fit.

Mode 1 uses four length bytes and five payload bytes, totaling 29.

```text
44 44 4D 00 01 01 03 00 01 01 01 01 01 01 11 00 00
01 04 03 01 01 01 01 02 00 01 01 07
```

Mode 2 uses stride two and eight payload bytes, totaling 29.

```text
44 44 4D 00 01 01 03 00 01 01 01 01 01 01 11 00 00
02 04 03 02 01 00 01 00 00 01 07 00
```

Mode 7 uses three runs of lengths 2, 1 and 1. The run count, six
descriptor bytes and four payload bytes give 31 bytes in all.

```text
44 44 4D 00 01 01 03 00 01 01 01 01 01 01 11 00 00
07 04 03 03 02 01 01 01 02 00 01 01 01 07
```

Mode 8 needs nine bits per item. The set bits are 0, 9, 26, 27, 28
and 29. Four high padding bits in the last byte are zero. The width
and five data bytes give 26 bytes, the automatic choice.

```text
44 44 4D 00 01 01 03 00 01 01 01 01 01 01 11 00 00
08 04 03 09 01 02 00 3C 00
```
