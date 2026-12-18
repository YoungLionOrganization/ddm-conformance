# StandardDDM list writer controls

One record or item contains STRING "ABC". Every metadata slot uses three
bytes, least significant byte first. The empty registry takes bytes
16–18, mode is at 19, count at 20–22 and layout data starts at 23.
The STD-WRITE cases compare the full output, including the registry.
The EMPTY variants set count to zero and keep only the mandatory framing.
The BAD-UTF8 variants change the last byte from 43 to FF. Both reader and
writer must reject it before a writer output file is created.

| Mode | Layout after count | Empty case |
| --- | --- | --- |
| 0 | Type 5, length 3, payload | No entries |
| 1 | Shared type 5, length 3, payload | Shared type only |
| 2 | Shared type 5, stride 3, payload | Writer selects stride 1 |
| 3 | Shared type 5, one block of one item, stride 3, payload | Zero blocks |
| 4 | Shared type 5, no validity plane, offsets 0 and 3, payload | Only offset 0 |
| 5 | Schema 7 revision 1, field 4 type 5 width 3, payload | Descriptor only |

The separate registered-list control uses the required list registry
in list-registry.md. The nullable control uses complete-layouts.md block
1 with only the minor version advanced to 1.1 for the writer. Its first
two zero-length spans have different validity bits, preserving the
distinction between an empty STRING and NULL.

## Mode 0

```text
44 44 4D 00 01 01 01 00 03 03 03 03 03 01 13 00
00 00 00 00 01 00 00 05 00 00 03 00 00 41 42 43
```

## Mode 1

```text
44 44 4D 00 01 01 01 00 03 03 03 03 03 01 13 00
00 00 00 01 01 00 00 05 00 00 03 00 00 41 42 43
```

## Mode 2

```text
44 44 4D 00 01 01 01 00 03 03 03 03 03 01 13 00
00 00 00 02 01 00 00 05 00 00 03 00 00 41 42 43
```

## Mode 3

```text
44 44 4D 00 01 01 01 00 03 03 03 03 03 01 13 00
00 00 00 03 01 00 00 05 00 00 01 00 00 01 00 00
03 00 00 41 42 43
```

## Mode 4

```text
44 44 4D 00 01 01 01 00 03 03 03 03 03 01 13 00
00 00 00 04 01 00 00 05 00 00 00 00 00 00 03 00
00 41 42 43
```

## Mode 5

```text
44 44 4D 00 01 01 01 00 03 03 03 03 03 01 13 00
00 00 00 05 01 00 00 07 00 00 01 00 00 01 00 00
04 00 00 05 00 00 03 00 00 41 42 43
```

For empty mode 1, converting to PackedDDM fixed mode changes profile
byte 6 to 03, mode byte 19 to 02 and appends stride 01 00 00. The shared
STRING descriptor at 23 survives. UINT optimization must reject this input.
An unregistered three-byte type must also fail conversion.

For the four nullable values in complete-layouts.md, clearing all validity
bits, zeroing all five offsets and removing the payload yields four NULLs
of declared type STRING. Repacking to offsets retains all these bytes and
advances only the minor version. Packed variable mode has no validity
plane and cannot preserve this declaration together with those NULLs.
