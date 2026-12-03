# 1.1 PackedDDM dictionary vector

```text
44 44 4D 00 01 01 03 00 01 01 02 01 02 01 12 00 00 00
09 03 00 05 02 00 01 00 41 02 00 42 43 01 00 01
```

The dictionary is ["A", "BC"] and the sequence is ["BC", "A", "BC"].
Changing the last index at byte 33 to two leaves a valid dictionary
and an invalid final reference. Lookup at ordinal zero can still
return "BC". Full validation must reject the file.
