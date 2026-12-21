# 1.1 PackedDDM dictionary vector

```text
44 44 4D 00 01 01 03 00 01 01 02 01 02 01 12 00 00 00
09 03 00 05 02 00 01 00 41 02 00 42 43 01 00 01
```

The dictionary is ["A", "BC"] and the sequence is ["BC", "A", "BC"].
Changing the last index at byte 33 to two leaves a valid dictionary
and an invalid final reference. Lookup at ordinal zero can still
return "BC". Full validation must reject the file.

## Repacking to a StandardDDM offset list

For `PCK-DICTIONARY-REPACK`, preserve the two-byte count and offset
widths and change the profile at byte 6 from 03 to 01. The 18-byte
header otherwise stays unchanged. Dictionary indices 1, 0, 1 expand
to BC, A, BC. Their UTF-8 lengths are 2, 1, 2.

Under the offset-indexed list rule in BOOTSTRAP-DRAFT.md the body
starts with mode 04, count 03 00, STRING type 05 and validity flag 00.
Four little-endian offsets 0, 2, 3 and 5 precede five payload bytes.
The result is 36 bytes.

```text
44 44 4D 00 01 01 01 00 01 01 02 01 02 01 12 00 00 00
04 03 00 05 00 00 00 02 00 03 00 05 00 42 43 41 42 43
```
