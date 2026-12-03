# Nested LIST and TUPLE vector

```text
44 44 4D 00 01 01 01 00 01 01 01 01 01 00 15 00
01 01 11 01 78
01 01 0A
02 03 01 2A 14 04 01 05 01 41
```

Field 1 is a LIST with UINT(42) at index 0 and a TUPLE containing STRING("A")
at index 1. The list starts at offset 24 and ends at offset 34. The tuple
starts at offset 30 and ends at offset 34. Change offset 32 from `01` to
`02` to make the nested STRING overrun the tuple. The reader reports
truncated input at offset 33.

[Format rules](https://github.com/YoungLionOrganization/ddm-spec/blob/main/FORMAT-1.1.md)

## Nested RECORD and UNION vector

```text
44 44 4D 00 01 01 01 00 01 01 01 01 01 00 1D 00
03 01 10 01 72 02 03 01 75 03 19 01 76
02 01 04 01 02 01 09 03 03 01 01 01
```

Root field 1 is a RECORD with nested field 2 of type UINT and value 9.
Field 2 is declared in the registry but does not appear directly in the
root. Root field 3 is a UNION whose active member is BOOL(true).
Byte 33 is the nested field ID. Replacing it with an undeclared ID
invalidates the record even though its bytes remain bounded.
