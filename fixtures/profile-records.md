# Candidate profile records

These complete-file examples follow the [bootstrap draft](https://github.com/YoungLionOrganization/ddm-spec/blob/main/BOOTSTRAP-DRAFT.md). The examples describe individual supported layouts. The complete profile conformance suite remains in development.

## SchemaDDM fixed and inline fields

```text
44 44 4D 00 01 00 02 00 01 01 02 01 02 01 12 00 00 00
05 01 00 01 01 00 02 00 07 03 03 00 08 05 00 00
06 00 00 01 00 01 00 41
```

The profile is SchemaDDM. Bytes 18 through 33 are the sequence and schema
descriptor. At offset 34 the record declares six payload bytes. Field 7 at
offset 36 is UINT(256). At offset 39 field 8 has length one and its payload
at offset 41 is STRING("A"). Increase the inline length at offset 39 to
two to exercise record-boundary rejection.

## PackedDDM fixed record array

```text
44 44 4D 00 01 00 03 00 01 01 02 01 02 01 12 00 00 00
05 02 00 01 01 00 02 00 07 03 03 00 08 01 01 00
FF 00 00 00
00 01 00 01
```

The first record covers offsets 34 through 37. It yields UINT(255) and
BOOL(false). The second record starts at offset 38. It yields UINT(256)
and BOOL(true). Removing the last byte makes the fixed-record extent
shorter than the two active records declared in the descriptor.

### Record edits · 7.1.1

SCH-INLINE-APPEND duplicates the eight bytes at offsets 34–41 after the
original row. The count at 19 becomes 02 00. The appended STRING occupies
offset 49. SCH-INLINE-ERASE-TRUNCATED removes the last payload byte from
the input. Erasing the damaged row must report truncated_input before
writing any output.

SCH-INLINE-GROW changes field 8 to "XY" (58 59). The record payload at
36 grows to seven bytes. Its length prefix at 34 and the field length
at 39 both grow by one. The DDM 1.0 header and three-byte UINT stay fixed.
