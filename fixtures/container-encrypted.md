# 1.1 encrypted ContainerDDM section

```text
44 44 4D 00 01 01 14 00 01 01 01 01 01 00 11 00 00 01
07 01 03 17 36
09 00 00 00 00 00 00 00
00 00 00 00 00 00 00 00 00 00 00 00
A3 55 7F 8E A4 D3 05 28 3E 64 1E 38 E1 D4 C8 14
8A E3 0D 3D 4C 60 6A 6E 06 4F C4 D2 BB F3 8C 18 72 60
```

Section 7 is required and encrypted with key ID 9. A test provider returns
an all-zero AES-256 key for key 9. The all-zero nonce is for this fixed
known-answer vector. The authenticated payload opens as an empty 1.0
StandardDDM document. Changing the section ID at byte 18 or modifying the
last ciphertext byte fails authentication. A build without OpenSSL opens
the directory but cannot read the encrypted child.
