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
