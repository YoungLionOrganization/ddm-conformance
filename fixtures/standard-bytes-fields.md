# StandardDDM 1.1 streamed BYTES fields

Candidate derived from the 1.1 bootstrap and the 1.0 field grammar. All
metadata widths are one byte. The header contains two BYTES definitions,
data and empty. Its length is 16 + 1 + 7 + 8 = 32 bytes. The body count
at 32 precedes ID 1 and five uninterpreted bytes, then ID 2 and a zero
length. The document ends at 42. Removing the last data byte and
the entire empty frame must produce a truncated first payload.

```text
44 44 4D 00 01 01 01 00 01 01 01 01 01 00 20 00
02 01 06 04 64 61 74 61 02 06 05 65 6D 70 74 79
02 01 05 00 FF 61 62 63 02 00
```

The reader copies through a two-byte buffer and must distinguish a present
zero-length value from absence. The writer receives only declared lengths,
field metadata and a stream of payload bytes. Short input may produce a
partial private result which the adapter discards. A 41-byte output cap
must fail before any output is accepted.

The forward-only reader consumes exactly the declared document length.
Even when field 1 has already been copied, a duplicate ID at byte 40 or
a nonzero length at 41 invalidates the operation. The adapter discards
any copied prefix on failure.

The field visitor emits IDs 1 and 2, lengths 5 and 0, and their payloads.
Repeating ID 1 at byte 40 leaves the first callback intact. Only the
full scan encounters the duplicate.
