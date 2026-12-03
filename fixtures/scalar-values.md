# 1.1 scalar payload vector

```text
44 44 4D 00 01 01 01 00 01 01 01 01 01 00 21 00
04 01 04 01 66 02 07 01 64 03 08 01 74 04 09 01 6E
04 01 04 00 00 80 3F 02 05 02 39 30 01 FD 03 01 FF 04 01 01
```

The header ends at byte 33. Fields yield FLOAT(1.0), DECIMAL(12345 × 10⁻³),
TIMESTAMP(−1 ns relative to epoch), and DURATION(+1 ns). The decimal
coefficient occupies offsets 43–44 and the exponent occupies offset 46.
Set the exponent length at offset 45 to zero to exercise empty-integer
rejection. Replace the declared FLOAT length at offset 35 with three to
exercise unsupported FLOAT width validation.
