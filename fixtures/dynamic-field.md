# Dynamic and opaque StandardDDM fields

```text
44 44 4D 00 01 01 01 00 01 01 01 01 01 00 19 00
02 01 1B 01 64 02 1A 01 78
02 01 02 03 2A 02 02 AA BB
```

Field 1 resolves to UINT(42). Its declared two-byte extent includes one
discriminator byte. Field 2 yields opaque bytes AA BB. Changing the
discriminator at byte 28 to 1B produces an unsupported type error.
Canonicalization of field 2 reports an unsupported logical representation.
