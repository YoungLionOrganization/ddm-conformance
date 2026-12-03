# 1.1 feature envelope vectors

The first vector is an empty StandardDDM field root with unknown optional
feature 0x0201. The feature payload is the two bytes `AA BB`. The registry
count at byte 16 is zero. The envelope begins at byte 17, the header ends
at byte 26, and the root count at byte 26 is zero.

```text
44 44 4D 00 01 01 01 00 01 01 01 01 01 00 1A 00
00
01 02 00 02 00 00 00 AA BB
00
```

| Change | Expected outcome |
|---|---|
| No change | Open, expose one opaque feature, validate empty root |
| At byte 19 change `00` to `01` | Reject unsupported required feature at byte 17 |
| At byte 20 change `02` to `03` | Reject truncated envelope at byte 24 even though the file has a byte at offset 26 |
| At byte 5 change `01` to `00` | Reject extra bytes in the 1.0 registry |
| At byte 5 change `01` to `02` | Reject unsupported format version |

[Format rules](https://github.com/YoungLionOrganization/ddm-spec/blob/main/FORMAT-1.1.md)
