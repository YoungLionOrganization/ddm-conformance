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
