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
