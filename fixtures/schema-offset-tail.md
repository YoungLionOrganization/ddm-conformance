# SchemaDDM offset-tail vector

```text
44 44 4D 00 01 01 02 00 01 01 02 01 02 01 12 00 00 00
08 01 00 01 01 00 03 00
07 03 03 00 08 05 00 00 09 05 00 00
0C 00 00 01 00 00 00 01 00 03 00 41 42 43
```

The record starts at byte 40 and carries a fixed UINT(256) followed by
offsets [0, 1, 3] and the variable data `ABC`. Field 8 yields "A";
field 9 yields "BC". Increasing the final offset at byte 47 to 4
causes the variable span to exceed the record.

SCH-OFFSET-TAIL-GROW replaces field 8 with "XY". The record length at
38 changes from 12 to 13, the offset table becomes [0, 2, 4], and the
new variable data is 58 59 42 43. Field 9 still reads "BC".
