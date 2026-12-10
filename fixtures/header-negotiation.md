# Header Negotiation, Version Skew, Width Bounds and Feature Envelope Vectors

Hand-crafted candidate vectors derived independently from
`ddm-spec/BOOTSTRAP-DRAFT.md` and `ddm-spec/FORMAT-1.1.md`.

## Block 1: Version 1.0 StandardDDM field root

25-octet 1.0 document with `1`-octet metadata widths, a single registry field
(`id=1`, `type=UINT (0x03)`, `name="a"`), `header_bytes = 21` (`0x0015`), and
one body entry (`id=1`, `len=1`, value `0x2a = 42`):

- `0..15`: `44 44 4d 00 01 00 01 00 01 01 01 01 01 00 15 00`
- `16..20`: `01 01 03 01 61` (registry count `1`, field `id=1`, `type=UINT`, `name="a"`)
- `21..24`: `01 01 01 2a` (body count `1`, field `id=1`, `len=1`, value `42`)

```text
44 44 4d 00 01 00 01 00 01 01 01 01 01 00 15 00
01 01 03 01 61 01 01 01 2a
```

## Block 2: Version 1.1 StandardDDM field root with optional feature envelopes

41-octet 1.1 document carrying the same field (`id=1`, `name="a"`, value `42`)
and two unknown optional feature envelopes (`id=0x8001`, `flags=0`, 1-byte
payload `0x55`; `id=0x8002`, `flags=0`, 1-byte payload `0x66`), giving
`header_bytes = 37` (`0x0025`):

- `0..15`: `44 44 4d 00 01 01 01 00 01 01 01 01 01 00 25 00`
- `16..20`: `01 01 03 01 61`
- `21..28`: `01 80 00 01 00 00 00 55`
- `29..36`: `02 80 00 01 00 00 00 66`
- `37..40`: `01 01 01 2a`

```text
44 44 4d 00 01 01 01 00 01 01 01 01 01 00 25 00
01 01 03 01 61 01 80 00 01 00 00 00 55 02 80 00
01 00 00 00 66 01 01 01 2a
```
