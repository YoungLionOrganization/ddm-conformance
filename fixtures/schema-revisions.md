# Schema revision and hybrid layout vectors

## Migrated schema 7 revision 2

The source is the mode 6 nullable example in `complete-layouts.md`.
The new descriptor orders field 6 first, widens UINT field 4 from two
to three bytes, and adds optional BOOL field 9. The migrated records
preserve the empty string, explicit null, absent fields and numeric zero.

The preview in SCH-PREVIEW must leave the output absent. Count 17 header
bytes, 13 descriptor and mode/count bytes and 4 + 5 record bytes at the
source. The target has 17 + 17 + 4 + 6 bytes. Of six target cells,
field 9 is missing twice and field 4 once. No missing cell has a default.
Only the second field 6 is null. A target retaining only field 6 loses
field 4, so the preview must reject that target before creating output.

```text
44 44 4D 00 01 01 02 00 01 01 01 01 01 01 11 00 00
07 02 07 02 03 06 05 00 02 04 03 03 01 09 01 01 01
03 01 01 00
05 03 02 00 00 00
```

## Hybrid schema 11 revision 3

Field 5 has inline capacity one, is dynamic, and permits overflow
and null. Field 9 is an optional unsigned integer with default 42.
The first row stores a dynamic STRING discriminator and two payload
bytes in overflow. The second row explicitly stores null for field 5.
Field 9 is absent in both rows.

```text
44 44 4D 00 01 01 02 00 01 01 01 01 01 01 11 00 00
0C 02 0B 03 02 05 1B 01 0A 09 03 01 05 01 2A
0D 01 01 01 03 00 00 00 00 00 00 05 CE BB
0A 01 00 00 00 00 00 00 00 00 00
```

The two payload bytes are the UTF-8 spelling of Greek lambda. The
first overflow offset is at byte 37. The first presence bitmap is at
byte 33. Changing its unused high bits makes the record invalid.
