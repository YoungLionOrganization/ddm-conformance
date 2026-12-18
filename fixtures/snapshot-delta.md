# Persistent DeltaDDM vector

Base:
```text
44 44 4D 00 01 00 01 00 01 01 01 01 01 00 15 00 01 01 03 01 61 01 01 01 14
```

Delta:
```text
44 44 4D 00 01 01 0D 00 01 01 01 01 01 01 11 00 00 0B 01 19 19
FF 70 9B F9 4A 89 53 2F 5B 3E 25 42 37 9D 2A C3 72 55 C2 28 5C 11 E9 88 96 ED 9C 8C 64 8F 3F D4
53 44 4D 93 48 8A C6 92 73 5E 62 82 2B BA 90 C4 82 F9 86 74 36 6B 03 49 DD 73 7B 59 DF A5 F5 64
18 01 01 15
```

The one edit replaces byte 24, updating the UINT field from 20 to 21.
The base and target are both 25 bytes. Changing the declared removal
length to two crosses the base extent. Altering the stored target digest
does not invalidate framing, but must prevent snapshot publication.

The API controls read both SHA-256 values, extents and edits, including
the first absent index. The writer has exactly 89 bytes for replacement
and one byte less in the rejection case. A second encoding replaces the
length and value at offsets 23–24 using three edits at base coordinate
23. Insert 01, insert 15, then remove two original bytes. The expected
target and its SHA-256 stay the same. Moving one removal into the first
edit preserves the total length but makes the next edit overlap. Both
reader and writer must reject that ordering.
