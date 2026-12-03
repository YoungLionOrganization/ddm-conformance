# 1.1 SchemaDDM default vector

```text
44 44 4D 00 01 01 02 00 01 01 02 01 02 01 12 00 00 00
07 02 00 01 02 00 01 00
07 03 01 00 07 01 00 2A
02 00 00 00
02 00 01 00
```

Schema 1 revision 2 defines optional nullable field 7 with default UINT(42).
The first record omits it. Raw access returns absence and resolved access
returns UINT(42). The second record contains an explicit NULL. Both lookup
methods return NULL. Record index 2 is out of range and returns absence
in either method. Clearing the optional bit at byte 30 while retaining the
default bit makes the schema invalid.
