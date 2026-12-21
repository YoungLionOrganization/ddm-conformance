# Additional complete-file layout controls

These candidate vectors use the
[1.0 draft](https://github.com/YoungLionOrganization/ddm-spec/blob/main/BOOTSTRAP-DRAFT.md)
and the [1.1 additions](https://github.com/YoungLionOrganization/ddm-spec/blob/main/FORMAT-1.1.md).
Each value below follows from the declared lengths, widths and little-endian
payload bytes. All byte locations are zero-based.

## StandardDDM nullable offset list

```text
44 44 4D 00 01 00 01 00 01 01 01 01 01 01 11 00 00
04 04 05 01 0D 00 00 00 02 04 C3 A9 58 59
```

The four STRING slots use validity bits 1, 0, 1, 1 and offsets
[0, 0, 0, 2, 4]. In order they yield an empty string, NULL, "é" and
"XY". The end offset is four. Setting the preceding offset at byte 25
to five violates monotonicity at the end of the table.

## StandardDDM mixed root

```text
44 44 4D 00 01 01 01 00 01 01 01 01 01 02 11 00 00
02 00 01 01 1C 19 01 01 01 35 16
44 44 4D 00 01 00 01 00 01 01 01 01 01 00 15 00 01 01 03 01 61 01 01 01 14
44 44 4D 00 01 00 01 00 01 01 01 01 01 01 11 00 00 00 01 01 01 01
```

Two child files begin at bytes 28 and 53. Field 1 in the first child is
UINT(20). Element zero in the second child is BOOL(true). Increasing
the first child's length from 25 to 26 at byte 22 overlaps the second child.

## PackedDDM variable-width list

```text
44 44 4D 00 01 00 03 00 01 01 01 01 01 01 11 00 00
01 03 03 01 FF 02 00 01 03 00 00 01
```

The common type is UINT. The three lengths are 1, 2 and 3, and the values
are 255, 256 and 65536. Increasing the final item's length at byte 25 to
four makes its payload exceed the file extent.

## PackedDDM fixed-width list

```text
44 44 4D 00 01 00 03 00 01 01 01 01 01 01 11 00 00
02 04 03 03 0A 00 00 14 00 00 00 01 00 00 00 01
```

The shared three-byte stride yields UINT values 10, 20, 256 and 65536.
Removing the final byte leaves the fourth element incomplete.

## PackedDDM adaptive list

```text
44 44 4D 00 01 00 03 00 01 01 01 01 01 01 11 00 00
03 04 03 03 02 01 0A 14 01 02 00 01 01 03 00 00 01
```

Three blocks store UINT values 10 and 20 at width one, 256 at width
two, and 65536 at width three. Removing the final byte makes the third
block's payload shorter than its count times stride.

## SchemaDDM fixed record sequence

```text
44 44 4D 00 01 00 02 00 01 01 01 01 01 01 11 00 00
05 02 07 01 02 04 03 03 06 01 01
FF 00 00 00 00 01 00 01
```

Schema 7 revision 1 has fields 4 (UINT, three bytes) and 6 (BOOL, one
byte). The two records are (255, false) and (256, true).
Removing the final byte makes the second fixed record incomplete.

SCH-RELATION-LESS changes byte 26 to UINT, so field 6 is strictly
less than field 4 in both rows (0 < 255 and 1 < 256). In
SCH-RELATION-EQUAL the three bytes at 32 instead encode 1. The
strict comparison first fails in row 1 at its right operand, field 4.

## SchemaDDM optional and nullable fields

```text
44 44 4D 00 01 00 02 00 01 01 01 01 01 01 11 00 00
06 02 07 01 02 04 03 02 01 06 05 00 02
03 02 02 00
04 03 01 00 00
```

Field 4 is optional UINT with width two. Field 6 is nullable STRING with
an inline length. The first record has field 4 absent and field 6 equal
to the empty string. The second record has field 4 equal to zero and
field 6 explicitly NULL. Removing byte 36 removes the second record's
validity bitmap and leaves its declared body incomplete.

For SCH-RELATION-PRESENCE, field 6 requires field 4. The empty string
counts as present, so row 0 already violates the rule at field 4.

## ContainerDDM mixed profiles and unknown optional section

```text
44 44 4D 00 01 00 14 00 01 01 01 01 01 00 11 00 00
03 01 01 01 21 19 02 03 01 3A 19 03 FF 00 53 01
44 44 4D 00 01 00 01 00 01 01 01 01 01 00 15 00 01 01 03 01 61 01 01 01 14
44 44 4D 00 01 00 03 00 01 01 01 01 01 01 11 00 00 02 02 03 02 01 00 00 01
AA
```

The directory ends at byte 33. Sections 1 and 2 have 25 bytes each and
contain StandardDDM and PackedDDM respectively. Section 3 begins at
byte 83 and has one opaque byte. Setting its flag at byte 30 to one
makes an unknown section required. Moving the first section start from
33 to 34 at byte 21 makes the directory noncontiguous. Changing the
field child's magic at byte 33 makes that required child invalid.

CNT-STREAM-REPLACE writes a 1.1 parent with an empty Standard 1.1 child
at byte 33. A 17-byte header and zero field count occupy 18 bytes,
seven fewer than the original. The other starts move to 51 and 76.
The Packed child and opaque byte are unchanged. Declaring one extra
input byte must fail without creating the destination.

## StandardDDM adaptive list

```text
44 44 4D 00 01 01 01 00 01 01 01 01 01 01 11 00 00
03 04 03 03 02 01 0A 14 01 02 00 01 01 03 00 00 01
```

The 1.1 StandardDDM profile permits the same adaptive body as the
PackedDDM vector above. Decreasing the block count at byte 20 to two
leaves the third block unaccounted for.

## StandardDDM shared-schema record sequence

```text
44 44 4D 00 01 01 01 00 01 01 01 01 01 01 11 00 00
05 02 07 01 02 04 03 03 06 01 01
FF 00 00 00 00 01 00 01
```

The 1.1 StandardDDM profile permits the fixed record sequence body
described for SchemaDDM above. Changing schema field 6 at byte 25 to
4 duplicates its ID in the shared descriptor.

CNT-VISIT-SECTIONS opens profiles 1 and 3 in order and reports the
optional unknown profile 255 as opaque. Replacing the second magic at
58 with zero must fail after the first callback. Stopping there succeeds.
