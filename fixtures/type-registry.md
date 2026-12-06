# StandardDDM custom type registry

These complete StandardDDM 1.1 documents use required feature 0x0002.
Their registry identity is bytes 10–1F, registry revision is 7, stable type
identity is bytes 00–0F and type revision is 3. The base is UINT. The
first uses local ID 300 and a padded magnitude. The second uses local ID
400, a different display name and an unpadded magnitude. Their canonical
values are identical. The third uses a different namespace.

The first document's canonical bytes were constructed independently by
prefixing the canonical UINT node with the namespace, stable ID and type
revision. The length covers the body following the 0xFF marker and length.

```text
44 44 4D 00 01 01 01 00 01 02 01 01 01 00 62 00
01 01 2C 01 01 63 02 00 01 45 00 00 00 01 10 11
12 13 14 15 16 17 18 19 1A 1B 1C 1D 1E 1F 07 00
00 00 00 00 00 00 01 00 2C 01 00 01 02 03 04 05
06 07 08 09 0A 0B 0C 0D 0E 0F 03 00 00 00 00 00
00 00 03 08 05 6F 72 67 2E 74 65 73 74 43 6F 75
6E 74 01 01 02 2A 00
```

```text
44 44 4D 00 01 01 01 00 01 02 01 01 01 00 62 00
01 01 90 01 01 63 02 00 01 45 00 00 00 01 10 11
12 13 14 15 16 17 18 19 1A 1B 1C 1D 1E 1F 07 00
00 00 00 00 00 00 01 00 90 01 00 01 02 03 04 05
06 07 08 09 0A 0B 0C 0D 0E 0F 03 00 00 00 00 00
00 00 03 08 05 6F 72 67 2E 74 65 73 74 54 6F 74
61 6C 01 01 01 2A
```

```text
44 44 4D 00 01 01 01 00 01 02 01 01 01 00 63 00
01 01 2C 01 01 63 02 00 01 46 00 00 00 01 10 11
12 13 14 15 16 17 18 19 1A 1B 1C 1D 1E 1F 07 00
00 00 00 00 00 00 01 00 2C 01 00 01 02 03 04 05
06 07 08 09 0A 0B 0C 0D 0E 0F 03 00 00 00 00 00
00 00 03 09 05 6F 72 67 2E 6F 74 68 65 72 43 6F
75 6E 74 01 01 01 2A
```
