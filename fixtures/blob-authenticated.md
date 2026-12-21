# Independently authenticated BlobDDM chunk

This profile 0x10 mode 13 fixture encodes the five ASCII bytes `proof`
using the raw codec. The fixture uses a public all-zero AES-256 test key
with key ID 9, an identity of bytes 00–0F and a nonce of bytes 10–1B.
The ciphertext and tag were computed with Python cryptography. CRC32C
covers ciphertext only and the AAD follows the authenticated BlobDDM
chunk specification.

```text
44 44 4D 00 01 01 10 00 01 01 01 01 01 01 11 00
00 0D 01 00 01 02 03 04 05 06 07 08 09 0A 0B 0C
0D 0E 0F 09 00 00 00 00 00 00 00 00 05 05 BE 4F
E9 1A 10 11 12 13 14 15 16 17 18 19 1A 1B 0B 21
73 93 D3 CC B0 59 EE 0D A6 F2 0C CE 5C 10 E6 93
77 41 18
```

The streaming writer case reads a freshly generated document with an
independent Python decoder. It checks the bootstrap, both raw chunk extents,
ciphertext CRC32C, nonce uniqueness, AAD, authenticated plaintext and exact
end of file. The enabled run needs Python's `cryptography` package. The
disabled run verifies that an unavailable provider does not leave an output.

### LazyDDM resolver lifetime

Request the first five bytes with the published test key, then withdraw
the key and request the same range. The default reader must consult the
resolver again and report key_unavailable without a cached entry. Without
OpenSSL the initial read must report provider_unavailable.

LAZY-CHUNK-RECHECK reads the entire chunk at index zero. With the
provider enabled, only the first call returns the five bytes of proof.
After withdrawal the second call must return key_unavailable and the
cache must be empty. With the provider disabled, the first access
reports provider_unavailable without delivering any bytes.
