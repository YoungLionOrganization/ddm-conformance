# SchemaDDM capacity and overflow

```text
44 44 4D 00 01 01 02 00 01 01 01 01 01 01 11 00
00 09 01 01 01 01 01 05 02 01 08 01 03 00 00 00 41 42 43
```

The one STRING field has inline capacity two and permits overflow.
The record's five-byte slot refers to the three-byte overflow payload
"ABC". Set the overflow offset at byte 29 to one to make the region
noncontiguous. Set the first inline padding byte at byte 30 to one
to make the overflow slot invalid.

SCH-CAPACITY-APPEND copies bytes 26–34 after the first record and changes
the count at 18 to two. The second tail begins at 41. Its stored overflow
offset remains zero because the origin belongs to that record.

SCH-CAPACITY-COMPACT shrinks "ABC" to "XY". The new length equals the
capacity of two. The frame at 26 becomes 05 00 02 00 58 59 (record
length, inline kind, payload length, zero offset and two bytes). There
is no remaining overflow tail.

## Two overflow targets per row

```text
44 44 4d 00 01 01 02 00 01 01 01 01 01 01 11 00
00 09 02 01 01 02 01 05 02 01 02 05 02 01
11 01 03 00 00 00 01 04 03 00 00 41 42 43 44 45 46 47
11 01 03 00 00 00 01 04 03 00 00 78 79 7a 31 32 33 34
```

The first length byte at 30 covers two five-byte slots and seven tail
bytes. The second STRING starts at offset three within each local tail.
Shrinking ABC to XY moves DEFG to tail offset zero and reduces row 0
to fourteen bytes. Growing ABC to LONG! moves DEFG to offset five and
increases the row to nineteen bytes. Row 1 starts at a new file offset
and must remain byte-identical. The larger document needs 68 bytes.

An offset of four at byte 38 leaves an invalid gap. Replacing the first
value must reject that input and produce no output.

Indexing every row yields boundaries 30, 48 and 66 including the end.
Increasing the second length at 48 by one must fail on open. Invalid
UTF-8 at byte 62 instead permits selective access to row 0 while full
validation fails. The lookup bound is one record length prefix.

The row visitor reports payload offsets 41 and 44 for the first row,
59 and 62 for the second. Each pair has lengths 3 and 4. A bad byte at
62 must fail before a second callback. Stopping after row 0 succeeds.
