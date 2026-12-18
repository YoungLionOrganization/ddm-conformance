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

## Chain and generation controls

The first target (block 3) has value 21. Its complete bytes are the
second base. The next patch (block 4) sets byte 24 to 16 hex, yielding
value 22. Each patch binds its own base and target with SHA-256.

```text
44 44 4D 00 01 00 01 00 01 01 01 01 01 00 15 00
01 01 03 01 61 01 01 01 15
```

```text
44 44 4D 00 01 01 0D 00 01 01 01 01 01 01 11 00
00 0B 01 19 19 53 44 4D 93 48 8A C6 92 73 5E 62
82 2B BA 90 C4 82 F9 86 74 36 6B 03 49 DD 73 7B
59 DF A5 F5 64 0A 42 50 08 A7 F9 36 93 5C C5 19
F8 D6 69 ED 41 74 EE D5 7E 35 DA FA D8 15 1D AE
07 23 01 C6 C9 18 01 01 16
```

The same replacement from 20 to 21 has two other physical encodings.
The file writer uses four-byte lengths for a 64 MiB limit and one-byte
offsets (block 5). The streaming writer uses eight-byte lengths and
offsets (block 6). The zero registry count, edit count and insertion
length use the length width. Base size, target size, position and
removal use the offset width. Digests and the inserted byte are invariant.

```text
44 44 4D 00 01 01 0D 00 01 01 04 01 01 01 14 00
00 00 00 00 0B 01 00 00 00 19 19 FF 70 9B F9 4A
89 53 2F 5B 3E 25 42 37 9D 2A C3 72 55 C2 28 5C
11 E9 88 96 ED 9C 8C 64 8F 3F D4 53 44 4D 93 48
8A C6 92 73 5E 62 82 2B BA 90 C4 82 F9 86 74 36
6B 03 49 DD 73 7B 59 DF A5 F5 64 18 01 01 00 00
00 15
```

```text
44 44 4D 00 01 01 0D 00 01 01 08 01 08 01 18 00
00 00 00 00 00 00 00 00 0B 01 00 00 00 00 00 00
00 19 00 00 00 00 00 00 00 19 00 00 00 00 00 00
00 FF 70 9B F9 4A 89 53 2F 5B 3E 25 42 37 9D 2A
C3 72 55 C2 28 5C 11 E9 88 96 ED 9C 8C 64 8F 3F
D4 53 44 4D 93 48 8A C6 92 73 5E 62 82 2B BA 90
C4 82 F9 86 74 36 6B 03 49 DD 73 7B 59 DF A5 F5
64 18 00 00 00 00 00 00 00 01 00 00 00 00 00 00
00 01 00 00 00 00 00 00 00 15
```
