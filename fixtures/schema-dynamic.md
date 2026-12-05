# SchemaDDM inline records with a dynamic field

Schema ID 7 revision 1 declares field ID 4 as dynamic with inline length.
The two records share that descriptor. Their actual types are UINT(42)
and STRING("AB"). The one-byte TYPE discriminator is part of each field
payload. Between them the two records can differ in both logical type
and physical width without changing the schema revision.

```text
44 44 4D 00 01 01 02 00 01 01 01 01 01 01 11 00 00
05 02 07 01 01 04 1B 00
03 02 03 2A
04 03 05 41 42
```

Replacing byte 31 with a dynamic discriminator creates a recursively
dynamic field. It leaves record zero readable and fails full validation.
