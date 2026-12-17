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
