# SchemaDDM writer boundary worksheet

These candidate vectors use DDM 1.1, schema 7 revision 1 and two fields.
They exercise the smallest and largest supported metadata widths W.
All numbers wider than one byte are little endian. The header ends at
16 + W, immediately after the empty registry. The one-byte mode is
followed by count 1, schema 7, revision 1 and field count 2, each W bytes.

Field 4 is UINT 42 (one byte). Field 6 is STRING "AB" (41 42). The table
below derives each record independently of Core. The first descriptor
always has width 1. Mode 5 fixed uses width 2 for field 6. Capacity modes
use width 1 and permit overflow for field 6 only. The other layouts use
width zero for field 6. Optional, nullable and default flags are clear.
Presence layouts mark both fields present and valid (03 03).

| Layout | Bytes following the record length | Body length |
| --- | --- | --- |
| 5 fixed | 2A 41 42, no length prefix | 3 |
| 5 inline | 2A, length 2, 41 42 | 3 + W |
| 6 and 7 | 03 03, then the inline body | 5 + W |
| 8 | 2A, offsets 0 and 2, 41 42 | 3 + 2W |
| 9 | Two slots, then 41 42 | 6 + 4W |
| 12 | 03 03, then the mode 9 body | 8 + 4W |

Each slot has a kind byte, W-byte length, W-byte zero offset and one
inline byte. Slot 1 has kind 0, length 1 and byte 2A. Slot 2 has kind
1, length 2 and zero padding. Its overflow begins at tail offset zero.

The EMPTY case changes only the count and removes the entire frame.
DUPLICATE changes the second field ID to 4. The matching writer must
reject duplicate declarations before creating an output file. All
positive writer outputs are checked byte for byte against these blocks.

## Mode 5 · fixed, W = 1

```text
44 44 4D 00 01 01 02 00 01 01 01 01 01 01 11 00
00 05 01 07 01 02 04 03 01 06 05 02 2A 41 42
```

## Mode 5 · fixed, W = 8

```text
44 44 4D 00 01 01 02 00 08 08 08 08 08 01 18 00
00 00 00 00 00 00 00 00 05 01 00 00 00 00 00 00
00 07 00 00 00 00 00 00 00 01 00 00 00 00 00 00
00 02 00 00 00 00 00 00 00 04 00 00 00 00 00 00
00 03 00 00 00 00 00 00 00 01 00 00 00 00 00 00
00 06 00 00 00 00 00 00 00 05 00 00 00 00 00 00
00 02 00 00 00 00 00 00 00 2A 41 42
```

## Mode 5 · inline, W = 1

```text
44 44 4D 00 01 01 02 00 01 01 01 01 01 01 11 00
00 05 01 07 01 02 04 03 01 06 05 00 04 2A 02 41
42
```

## Mode 5 · inline, W = 8

```text
44 44 4D 00 01 01 02 00 08 08 08 08 08 01 18 00
00 00 00 00 00 00 00 00 05 01 00 00 00 00 00 00
00 07 00 00 00 00 00 00 00 01 00 00 00 00 00 00
00 02 00 00 00 00 00 00 00 04 00 00 00 00 00 00
00 03 00 00 00 00 00 00 00 01 00 00 00 00 00 00
00 06 00 00 00 00 00 00 00 05 00 00 00 00 00 00
00 00 00 00 00 00 00 00 00 0B 00 00 00 00 00 00
00 2A 02 00 00 00 00 00 00 00 41 42
```

## Mode 6 · nullable, W = 1

```text
44 44 4D 00 01 01 02 00 01 01 01 01 01 01 11 00
00 06 01 07 01 02 04 03 01 00 06 05 00 00 06 03
03 2A 02 41 42
```

## Mode 6 · nullable, W = 8

```text
44 44 4D 00 01 01 02 00 08 08 08 08 08 01 18 00
00 00 00 00 00 00 00 00 06 01 00 00 00 00 00 00
00 07 00 00 00 00 00 00 00 01 00 00 00 00 00 00
00 02 00 00 00 00 00 00 00 04 00 00 00 00 00 00
00 03 00 00 00 00 00 00 00 01 00 00 00 00 00 00
00 00 06 00 00 00 00 00 00 00 05 00 00 00 00 00
00 00 00 00 00 00 00 00 00 00 00 0D 00 00 00 00
00 00 00 03 03 2A 02 00 00 00 00 00 00 00 41 42
```

## Mode 7 · defaults, W = 1

```text
44 44 4D 00 01 01 02 00 01 01 01 01 01 01 11 00
00 07 01 07 01 02 04 03 01 00 06 05 00 00 06 03
03 2A 02 41 42
```

## Mode 7 · defaults, W = 8

```text
44 44 4D 00 01 01 02 00 08 08 08 08 08 01 18 00
00 00 00 00 00 00 00 00 07 01 00 00 00 00 00 00
00 07 00 00 00 00 00 00 00 01 00 00 00 00 00 00
00 02 00 00 00 00 00 00 00 04 00 00 00 00 00 00
00 03 00 00 00 00 00 00 00 01 00 00 00 00 00 00
00 00 06 00 00 00 00 00 00 00 05 00 00 00 00 00
00 00 00 00 00 00 00 00 00 00 00 0D 00 00 00 00
00 00 00 03 03 2A 02 00 00 00 00 00 00 00 41 42
```

## Mode 8 · offsets, W = 1

```text
44 44 4D 00 01 01 02 00 01 01 01 01 01 01 11 00
00 08 01 07 01 02 04 03 01 06 05 00 05 2A 00 02
41 42
```

## Mode 8 · offsets, W = 8

```text
44 44 4D 00 01 01 02 00 08 08 08 08 08 01 18 00
00 00 00 00 00 00 00 00 08 01 00 00 00 00 00 00
00 07 00 00 00 00 00 00 00 01 00 00 00 00 00 00
00 02 00 00 00 00 00 00 00 04 00 00 00 00 00 00
00 03 00 00 00 00 00 00 00 01 00 00 00 00 00 00
00 06 00 00 00 00 00 00 00 05 00 00 00 00 00 00
00 00 00 00 00 00 00 00 00 13 00 00 00 00 00 00
00 2A 00 00 00 00 00 00 00 00 02 00 00 00 00 00
00 00 41 42
```

## Mode 9 · capacity, W = 1

```text
44 44 4D 00 01 01 02 00 01 01 01 01 01 01 11 00
00 09 01 07 01 02 04 03 01 00 06 05 01 01 0A 00
01 00 2A 01 02 00 00 41 42
```

## Mode 9 · capacity, W = 8

```text
44 44 4D 00 01 01 02 00 08 08 08 08 08 01 18 00
00 00 00 00 00 00 00 00 09 01 00 00 00 00 00 00
00 07 00 00 00 00 00 00 00 01 00 00 00 00 00 00
00 02 00 00 00 00 00 00 00 04 00 00 00 00 00 00
00 03 00 00 00 00 00 00 00 01 00 00 00 00 00 00
00 00 06 00 00 00 00 00 00 00 05 00 00 00 00 00
00 00 01 00 00 00 00 00 00 00 01 26 00 00 00 00
00 00 00 00 01 00 00 00 00 00 00 00 00 00 00 00
00 00 00 00 2A 01 02 00 00 00 00 00 00 00 00 00
00 00 00 00 00 00 00 41 42
```

## Mode 12 · hybrid, W = 1

```text
44 44 4D 00 01 01 02 00 01 01 01 01 01 01 11 00
00 0C 01 07 01 02 04 03 01 00 06 05 01 08 0C 03
03 00 01 00 2A 01 02 00 00 41 42
```

## Mode 12 · hybrid, W = 8

```text
44 44 4D 00 01 01 02 00 08 08 08 08 08 01 18 00
00 00 00 00 00 00 00 00 0C 01 00 00 00 00 00 00
00 07 00 00 00 00 00 00 00 01 00 00 00 00 00 00
00 02 00 00 00 00 00 00 00 04 00 00 00 00 00 00
00 03 00 00 00 00 00 00 00 01 00 00 00 00 00 00
00 00 06 00 00 00 00 00 00 00 05 00 00 00 00 00
00 00 01 00 00 00 00 00 00 00 08 28 00 00 00 00
00 00 00 03 03 00 01 00 00 00 00 00 00 00 00 00
00 00 00 00 00 00 2A 01 02 00 00 00 00 00 00 00
00 00 00 00 00 00 00 00 00 41 42
```
