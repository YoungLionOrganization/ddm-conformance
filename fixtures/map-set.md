# MAP and SET vectors

```text
44 44 4D 00 01 01 01 00 01 01 01 01 01 00 19 00
02 01 12 01 6D 02 13 01 73
02 01 07 01 03 01 01 05 01 41
02 08 02 03 01 01 03 02 00 01
```

Field 1 is the map UINT(1) → STRING("A"). Field 2 is the set of
UINT(1) and UINT(256). The last two bytes are the little-endian
encoding of 256. Replacing them with `01 00` encodes another UINT(1).
That successor must be rejected as a duplicate even though the element
has a different physical width.

STD-VISIT-MAP-PAIR adds UINT(2) to STRING("B") in the same map.
The extra six bytes increase the length at byte 27 from 7 to 13.
The entry count at 28 becomes two. The set remains unchanged.
