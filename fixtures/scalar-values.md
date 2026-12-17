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

## FLOAT boundary cases · 5.1.3

Each STD-FLOAT32 or STD-FLOAT64 case replaces the length at offset 35
and the four original bytes at 36–39 together. Field 1 keeps type 04.
The CLI must preserve the exact little-endian payload, including NaN
sign and payload. The adapter returns canonical type 04, length 8 in
eight little-endian bytes and a binary64 body (FORMAT-1.1, lines 218–224).

For each width, use fractions 1 and all ones for subnormals, then zero
and all ones at the normal boundaries. The least positive binary32 subnormal is 2⁻¹⁴⁹,
so the binary64 exponent is 1023 − 149 = 874 with zero fraction.
The largest subnormal is (2²³ − 1) × 2⁻¹⁴⁹. The least normal is 2⁻¹²⁶.
The greatest finite value is (2 − 2⁻²³) × 2¹²⁷. Python struct unpack
with format `<f` and pack with `<d` supplied the exact widening check.
Binary64 finite magnitudes and both infinity signs retain their bytes.
Both zeros canonicalize to eight zero bytes. Both NaN examples use
canonical word 7ff8000000000000 without evaluating a signaling NaN.
