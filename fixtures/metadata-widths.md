# StandardDDM context change

The first document has one-byte metadata. The second independently frames
the same registry, RECORD and UNION with two-byte ID, TYPE and LENGTH.
The UINT and BOOLEAN payloads keep their original lengths and bytes.

```text
44 44 4D 00 01 01 01 00 01 01 01 01 01 00 1D 00
03 01 10 01 72 02 03 01 75 03 19 01 76 02 01 04
01 02 01 09 03 03 01 01 01
```

```text
44 44 4D 00 01 01 01 00 02 02 02 01 01 00 27 00
03 00 01 00 10 00 01 00 72 02 00 03 00 01 00 75
03 00 19 00 01 00 76 02 00 01 00 07 00 01 00 02
00 01 00 09 03 00 05 00 01 00 01 00 01
```
