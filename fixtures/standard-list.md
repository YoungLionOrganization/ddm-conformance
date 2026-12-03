# Candidate StandardDDM list-root vectors

Each listing begins with a complete header and empty registry. Header length
is 18 bytes. The mode byte begins at offset 18. These cases use the
[candidate list grammar](https://github.com/YoungLionOrganization/ddm-spec/blob/docs/v0.1.0-reader-bootstrap/BOOTSTRAP-DRAFT.md#standardddm-list-root-candidate).

Heterogeneous `[UINT(1), STRING("A")]`.

```text
44 44 4D 00 01 00 01 00 01 01 02 01 02 01 12 00
00 00
00 02 00
03 01 00 01
05 01 00 41
```

Homogeneous variable-width `[UINT(255), UINT(256)]`.

```text
44 44 4D 00 01 00 01 00 01 01 02 01 02 01 12 00
00 00
01 02 00 03
01 00 FF
02 00 00 01
```

Homogeneous fixed-width `[UINT(255), UINT(65536)]` with a three-byte stride.

```text
44 44 4D 00 01 00 01 00 01 01 02 01 02 01 12 00
00 00
02 02 00 03 03 00
FF 00 00
00 00 01
```

For each file, requesting index 2 returns absence. Removing the final byte
produces a truncated-input error during validation. For the fixed layout,
opening the file detects the truncation before returning a reader.
