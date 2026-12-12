# Canonical value expectations

- UINT payloads `01` and `01 00` both yield
  `03 01 00 00 00 00 00 00 00 01`.
- FLOAT binary32 payload `00 00 80 3F` and binary64 payload
  `00 00 00 00 00 00 F0 3F` both yield a FLOAT tag, an eight-byte
  body length of 8 and the binary64 payload.
- With LENGTH_WIDTH 1, DECIMAL payloads `01 78 01 FE` and
  `01 0C 01 FF` both represent 1.2. Their canonical decimal body is
  `01 00 00 00 00 00 00 00 0C 01 00 00 00 00 00 00 00 FF`.
- Reversing the two items in a SET preserves canonical value bytes.
  Reversing them in a LIST changes the output.

### Candidate · StandardDDM 1.1 FLOAT, 4 bytes

Field 1 starts at positive zero. Cases replace its payload at offset 24.
Expected canonical bodies use exact binary64 widening, positive zero and
the single quiet NaN 0x7ff8000000000000. Raw field output retains every bit.

```text
44 44 4d 00 01 01 01 00 01 01 01 01 01 00 15 00
01 01 04 01 66 01 01 04 00 00 00 00
```

### Candidate · StandardDDM 1.1 FLOAT, 8 bytes

Field 1 starts at positive zero. Cases replace its payload at offset 24.
Expected canonical bodies use exact binary64 widening, positive zero and
the single quiet NaN 0x7ff8000000000000. Raw field output retains every bit.

```text
44 44 4d 00 01 01 01 00 01 01 01 01 01 00 15 00
01 01 04 01 66 01 01 08 00 00 00 00 00 00 00 00
```

### Candidate · StandardDDM 1.1 FLOAT, 2 bytes

Reject this extent even though the containing field is complete.

```text
44 44 4d 00 01 01 01 00 01 01 01 01 01 00 15 00
01 01 04 01 66 01 01 02 00 00
```

### Candidate · StandardDDM 1.1 FLOAT, 16 bytes

Reject this extent even though the containing field is complete.

```text
44 44 4d 00 01 01 01 00 01 01 01 01 01 00 15 00
01 01 04 01 66 01 01 10 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00 00
```
