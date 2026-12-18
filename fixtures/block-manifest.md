# ImmutableDDM snapshot manifest

The base document is the 25-byte StandardDDM fixture in
[snapshot-delta.md](snapshot-delta.md). Split it into three eight-byte
blocks and a one-byte terminal block. Compute each block ID using
SHA-256. Prefix the block IDs with byte 0 for the four leaf hashes, then
hash adjacent pairs prefixed with byte 1 to produce the two subtree
hashes and the Merkle root. All expected digests were calculated using
Python hashlib independently of DDM Core. The in-memory and file-streaming
writers are compared separately against the same complete byte sequence.

```text
44 44 4D 42 01 00 00 00 08 00 00 00 00 00 00 00
19 00 00 00 00 00 00 00 04 00 00 00 00 00 00 00
2E 48 A6 B9 AA 8C EC 8B 50 61 BC F3 A8 72 BF 7E
1D 7F 90 22 DE DE 2D 32 F9 83 81 96 D7 42 E6 83
86 2C 52 30 04 C6 63 3B 34 89 34 99 69 93 1B AD
E6 B4 AA A3 ED 55 06 31 AB 54 44 4D FF F8 D0 75
9F 13 D0 E9 C1 6C 26 A4 1C 1B BC 1F 2E 57 E7 11
E0 5D 65 E8 AE 07 4B 69 B9 97 36 86 BF EB 28 E6
03 D6 D7 CD 52 44 AE 13 1C 6A 63 48 D5 5C E2 1B
0D 1E B6 C3 EF E9 CB D8 A4 3F 4C E1 B7 3C E9 96
83 89 1D 7F E8 5C 33 E5 2C 8B 4E 58 14 C9 2F B6
A3 B9 46 72 99 20 05 38 A6 BA BA A8 B4 52 D8 79
```

This DDMB value exercises the candidate snapshot API, without assigning a
standalone DDM profile code. The 64-byte header stores little-endian block
size, logical extent and count at offsets 8, 16 and 24, then the root at
32. Structural decoding reports those values and the four ordered IDs even
without a hash provider. It rejects inconsistent extents, trailing data,
truncation and a caller limit of three blocks.

Restoration uses an isolated directory populated directly from the base
bytes under the pinned lowercase digest names. The output must equal the
base. A changed root, ID or ID order must fail verification. Removing or
corrupting the final one-byte block exercises failure after three valid
blocks. No failure may publish the destination.

The reuse case splits the same base into 25 one-byte blocks. Eight
different byte values require eight files, including after a streaming
replay. The expected root follows the largest-power-of-two prefix rule
from [the storage draft](https://github.com/YoungLionOrganization/ddm-spec/blob/54794b8c401d15a8049cd33d59e1c215915940d66041fa10e52fe4c601215eaf/IMMUTABLE-STORAGE.md).
A separate eight-byte replay with an incorrect terminal block under the
right name must reject the existing content and leave it unchanged.
