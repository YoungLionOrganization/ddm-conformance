# Required list registry vector

The StandardDDM 1.1 heterogeneous list has one RECORD element. The base
header registry is empty. Its required feature 0x0001 contains descriptor
version 1 and two declarations. Field 5 is STRING, named `s`. Field 9 is
UINT, named `n`. The record stores field 9 first with the UINT 256 encoded
in two bytes, and then field 5 with one UTF-8 byte `A`. The record fields
store their IDs and lengths and use the descriptor for their types.

```text
44 44 4D 00 01 01 01 00 01 01 01 01 01 01 22 00
00
01 00 01 0A 00 00 00 01 02 05 05 01 73 09 03 01 6E
00 01 10 08 02 09 02 00 01 05 01 41
```

Marking the same envelope optional keeps it opaque and leaves the
nested field IDs unresolved. Changing descriptor version 1 to 2 must
reject the required feature. Reusing field ID 5 for the second entry
must fail before looking at the body.
