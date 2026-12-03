# ddm-conformance design requirements and engineering notes

The worked guidance below expands the architecture brief for this component. The numbered sections that follow preserve its requirements, examples and draft alternatives. Consult the [decision report](https://github.com/YoungLionOrganization/ddm-spec/blob/main/DECISIONS.md) before treating a proposed allocation or encoding as stable.

## Fixture contracts and review procedure

The published corpus should let a reader implementer answer three questions for each case. Which rules govern the bytes? What should the operation return? How can another person reproduce the assertion? A descriptor-only illustration can test one decoder routine. To test file dispatch, supply a complete header, sections and registry or schema in the locations declared by the chosen grammar.

| Manifest entry | Meaning |
| --- | --- |
| Case ID and revision | Stable case identity and the revision of its input and expectation |
| Authority | Specification commit or release, section number, approved decision where applicable, and candidate or approved status |
| Operation and scope | Decode a file, decode a bounded section, encode canonically, read by index, convert, or compare typed values |
| Input and context | Immutable bytes or content digest, byte count, offset origin, effective widths and byte order, referenced registries, schema and layout versions |
| Reader configuration | Admitted features and encodings, required external references and limits used to decide the case |
| Expected result | One typed value, a sequence of typed values, an exact canonical byte string, a preserved opaque field, or a specified error category |
| Review and provenance | Independent derivation, byte worksheet, authoring tool if any and revisions superseded by this case |

Use decimal text for expected integers larger than the common host range. Represent a missing field, present null, empty string and zero as distinguishable states. For references, compare target identity and sharing where these are observable. A recursive expansion of a cyclic graph cannot serve as its expected result. If a diagnostic location is part of an assertion, specify its origin and whether it identifies the field, its length or the first unavailable byte. Until the specification establishes that convention, assert the category and keep the offset as diagnostic evidence.

### Three worked cases

**StandardDDM field root.** In the complete draft file in section 9, bytes 0–15 form the bootstrap, bytes 16–17 give the registry count and bytes 18–41 describe three fields. The field count begins at byte 42. Byte offsets below are zero-based and ends are exclusive.

| Field | Start of entry | Payload range | Expected typed value |
| --- | ---: | --- | --- |
| 1, name | 44 | [47, 50) | STRING("Ali") |
| 2, age | 50 | [53, 54) | UINT(20) |
| 3, scope | 54 | [57, 61) | STRING("read") |

The 61 binary bytes have SHA-256 digest `d54a8ea1de85d91fef4804d33976f8bd24c282dc85f999c29ead806919eafce7`. The digest covers decoded bytes, excluding the whitespace of the hex listing. A 60-byte prefix still advertises four payload bytes for field 3 but supplies three. The candidate expectation is `TRUNCATED_INPUT` with no successful complete-file result. The case is tied to the draft 16-byte bootstrap and local field/type assignments.

**SchemaDDM schema-directed record.** With the schema in source section 16, the nine record bytes `00 01 00 14 03 00 41 6C 69` contain a 3-byte UINT at [0, 3), a 1-byte UINT at [3, 4), a 2-byte little-endian length at [4, 6) and UTF-8 data at [6, 9). The expected values are UINT(256), UINT(20) and STRING("Ali"). Bind the schema and framing explicitly in the fixture. A payload-only reader supplied with these nine bytes and no schema has insufficient information to infer field boundaries. In the negative sibling, remove byte 8 while keeping the schema and length field. Check that decoding reports the truncated final value. A separate evolution case can encode the first integer with a 4-byte schema field. Both controls should yield UINT(256) when bound to their respective revisions.

**PackedDDM fixed-width sequence.** With UINT, width 3, count 4 and little-endian order, the 12-byte payload `0A 00 00 14 00 00 00 01 00 00 00 01` yields [10, 20, 256, 65536]. Reading element 2 uses [6, 9). A missing final byte leaves the fourth element incomplete. Check the claimed extent against the supplied section before returning a successful full decode. For a block-adaptive sibling with the same values, two width-1 values occupy two bytes, a width-2 value occupies two bytes and a width-3 value occupies three bytes, excluding descriptors. A reader that carries the first block's stride into later blocks will return the wrong values or consume the wrong extent.

### Failure classification

Separate format validity from execution under a particular resource policy. A syntactically valid fixture may decode under one budget and return `RESOURCE_LIMIT` under a smaller one. Pin both configurations and compare the two expected results. Keep deliberately malformed cases small enough to isolate the condition under review.

| Control | Variation | Evidence to retain |
| --- | --- | --- |
| Supported framed extension preceding a known field | Reader lacks the optional extension but has a rule for skipping it | Position and value of the following field |
| Same file and reader capability | Mark the unknown extension required under the adopted grammar | Required-feature rejection, reader capability list and specification rule |
| Monotone offsets ending at the declared data length | Set an offset larger than the data extent | Offset-table rule and resulting error category |
| Complete record with valid schema and layout revision | Select an unsupported required version | Version fields actually inspected and compatibility rule |
| Registry containing unique IDs | Duplicate one ID under a rule that requires uniqueness | Offending registry and ID, plus diagnostic if defined |
| Fixed record or sequence that fits configured limits | Lower the maximum decoded elements below the declared count | Unchanged input digest, two distinct configurations and their outcomes |

Precedence between multiple defects requires a specification rule before an exact error category can be mandated. Keep multi-defect cases out of the single-fault corpus unless error precedence itself is the property under test.

### Interoperability and publishing

A release report records the reader build, fixture release, enabled profile/layout revisions and operation. For each profile, list required case count, passes, mismatches, unexpected exits and cases without an observed result. Every reported number should resolve to case IDs. For instance, a missing SCH-OPT result prevents a complete SchemaDDM reader claim even if every available StandardDDM and PackedDDM fixture passed.

Test old and new readers independently against old and new producer samples. Record schema version and physical layout version separately. A physical width increase with the same logical field IDs needs a case for each old and new layout plus an expected outcome for older readers lacking the new layout. Record any downgrade or opaque-field preservation contract exercised by a converter. Preserve old vector bytes when publishing a corrected or superseding case so an earlier report can be reproduced.

A fixture runner should expose the actual decoded logical value or structured error independently of its pass/fail comparison. A mismatch report should include the input digest and the first differing field, element or byte where available. If an adapter cannot express a required type or retrieve an error category, report missing evidence for that operation. The initial reader gate, canonical writer gate, optional profile claims and component-specific crash or runtime results each need an explicit scope and reproducible evidence.

---

# 9. Complete StandardDDM binary example
Consider the following binary example as a baseline test vector.

Logical data

```text
name  = "Ali"
age   = 20
scope = "read"
```

Registry:

```text
01 = name,  STRING
02 = age,   UINT
03 = scope, STRING
```

This example uses the following settings.

```text
ID_WIDTH = 1
TYPE_WIDTH = 1
LENGTH_WIDTH = 2
REF_WIDTH = 1
OFFSET_WIDTH = 2
BYTE_ORDER = LITTLE_ENDIAN
```

Minimal registry entry layout

```text
FIELD_ID | TYPE_ID | NAME_LENGTH | NAME_BYTES
```

Registry binary:

```text
03 00

01 05 04 00 6E 61 6D 65
02 03 03 00 61 67 65
03 05 05 00 73 63 6F 70 65
```

The registry occupies 26 bytes including the entry count.

Including the example's 16-byte bootstrap header, the header size is

```text
16 + 26 = 42 bytes
```

Header length:

```text
2A 00
```

Body:

```text
03 00

01 03 00 41 6C 69
02 01 00 14
03 04 00 72 65 61 64
```

All fields omit TYPE in the body.

The body occupies 19 bytes.

The complete minimal example file occupies

```text
42 + 19 = 61 bytes
```

Complete example

```text
44 44 4D 00 01 00 01 00
01 01 02 01 02 00 2A 00

03 00

01 05 04 00 6E 61 6D 65
02 03 03 00 61 67 65
03 05 05 00 73 63 6F 70 65

03 00

01 03 00 41 6C 69
02 01 00 14
03 04 00 72 65 61 64
```

This example applies to the selected minimal header and registry grammar.

Regenerate the test vectors if the final specification changes the header framing.

---

# 19. ColumnarDDM
ColumnarDDM must organize physical storage by column.

Example data

```text
id       name      age
1        Ali       20
256      Ece       NULL
65536    Çağ       21
```

Logical schema

```text
id:   UINT
name: STRING
age:  UINT, nullable
```

Physical column descriptors:

```text
id:
    TYPE = UINT
    ENCODING = FIXED_WIDTH
    WIDTH = 3

name:
    TYPE = STRING
    ENCODING = OFFSET_TABLE

age:
    TYPE = UINT
    ENCODING = FIXED_WITH_VALIDITY
    WIDTH = 1
```

If the schema determines TYPE, the column directory may omit it.

A self-describing column section may include an independent TYPE definition. Determine whether one is needed from the context in which the section must be read.

## 19.1. Columnar layout

```text
COLUMNAR HEADER

SCHEMA_REFERENCE
COLUMN_COUNT
ROW_COUNT

COLUMN_DIRECTORY
    FIELD_ID
    ENCODING
    WIDTH
    OFFSET
    LENGTH

COLUMN_BLOCKS
```

A column descriptor may include TYPE or TYPE_REFERENCE when needed.

## 19.2. UINT column

```text
TYPE = UINT
WIDTH = 3
COUNT = 3

01 00 00
00 01 00
00 00 01
```

The payload occupies 9 bytes.

Individual values omit TYPE and WIDTH.

## 19.3. STRING column

```text
VALUES:
    Ali
    Ece
    Çağ
```

Offset table:

```text
00 00 03 00 06 00 0B 00
```

Data:

```text
41 6C 69
45 63 65
C3 87 61 C4 9F
```

The offset table occupies 8 bytes and the STRING data occupies 11 bytes.

The total is 19 bytes.

## 19.4. Nullable UINT column

```text
VALUES:
    20
    NULL
    21
```

Validity bitmap:

```text
00000101
```

Hexadecimal:

```text
05
```

Data:

```text
14 00 15
```

Complete payload

```text
05 14 00 15
```

The `00` in the NULL slot must never be interpreted as a VALUE.

## 19.5. Complete ColumnarDDM binary example

Each column descriptor in this example includes a TYPE field so that it can be read independently.

Local encoding codes

```text
01 = FIXED_WIDTH
02 = OFFSET_TABLE
03 = FIXED_WITH_VALIDITY
```

Column header:

```text
01
03 00
03 00
```

Column directory:

```text
01 03 01 03 00 20 00 09 00
02 05 02 00 00 29 00 13 00
03 03 03 01 00 3C 00 04 00
```

Each directory entry has this layout.

```text
FIELD_ID | TYPE | ENCODING | WIDTH | OFFSET | LENGTH
```

Payload:

```text
0000: 01 03 00 03 00 01 03 01 03 00 20 00 09 00 02 05
0010: 02 00 00 29 00 13 00 03 03 03 01 00 3C 00 04 00
0020: 01 00 00 00 01 00 00 00 01 00 00 03 00 06 00 0B
0030: 00 41 6C 69 45 63 65 C3 87 61 C4 9F 05 14 00 15
```

The total is 64 bytes.

This size excludes the global header and registries.

An optimized, schema-dependent version of this example may omit the TYPE fields from the column directory as well.

## 19.6. Row groups

It must be possible to store one million records across multiple column blocks.

```text
ROW_GROUP 0
    id WIDTH = 1

ROW_GROUP 1
    id WIDTH = 2

ROW_GROUP 2
    id WIDTH = 3

ROW_GROUP 3
    id WIDTH = 4
```

The logical column type remains UINT across all groups.

Each row group may carry its own encoding and compression metadata.

ColumnarDDM must support the following features.

- Column projection.
- Predicate pushdown.
- Zone maps.
- Block-level minimum and maximum.
- Null counts.
- Dictionary statistics.
- Vectorized scanning.
- Late materialization.
- Column pruning.
- Adaptive integer width.
- Variable-width STRING.
- Nested columns.
- List columns.
- Optional field bitmap.
- Block compression.
- Immutable column blocks.
- Update delta blocks.
- Compaction.

For nested LIST and RECORD columns, define the parent-child relationships for offsets, presence, and validity.

Updating a variable-width STRING must be possible without rewriting the entire file. Evaluate block-level replacement or delta storage.

---

# 36. Managing metadata and VALUE overflow
DDM has two distinct growth problems.

## 36.1. VALUE width overflow

Example:

```text
UINT WIDTH = 1
VALUE = 255

ADD 1

REQUIRED WIDTH = 2
VALUE = 256
```

The profile and width policy must determine how to handle the overflow.

## 36.2. Metadata width overflow

Example:

```text
LENGTH_WIDTH = 1
Maximum representable length = 255
```

A one-byte LENGTH_WIDTH cannot represent the length of a 256-byte STRING.

In this case, consider:

- Header migration.
- Section-specific width override.
- New segment.
- Chunking.
- Explicit alternative metadata encoding.

Never silently change the width in the global header.

Existing binary data must remain readable using its original width.

## 36.3. Arithmetic safety

Avoid the following unsafe check in the decoder:

```cpp
if (offset + length > file_size) {
    return ERROR;
}
```

After verifying host type conversions, use subtraction-based bounds checks or checked arithmetic instead.

```cpp
if (offset > file_size ||
    length > file_size - offset) {
    return ERROR;
}
```

Check all of the following operations:

```text
OFFSET + LENGTH
COUNT * WIDTH
HEADER_SIZE + BODY_SIZE
INDEX * STRIDE
SHAPE PRODUCT
ALLOCATION SIZE
DECOMPRESSION SIZE
```

The format may support arbitrary-precision values without requiring a decoder to allocate unlimited RAM.

Treat resource limits and format capacity as separate concepts.

---

# 39. DDM Compression, Encryption, and Integrity
Compression, encryption, and integrity operations must be independent of the logical Type ID.

Example:

```text
TYPE = STRING
ENCODING = DICTIONARY
COMPRESSION = ZSTD
ENCRYPTION = NONE
```

Create a codec registry.

Evaluate suitable compression algorithms:

```text
NONE
LZ4
ZSTD
DEFLATE
```

These algorithms need not all be mandatory runtime dependencies.

The basic DDM Core must work without compression.

Each compressed block must carry:

```text
STORED_LENGTH
LOGICAL_LENGTH
COMPRESSION_CODEC
CODEC_PARAMETERS
```

Encrypted blocks must use authenticated encryption.

Key management must have security policies independent of the file format.

Ensure nonce uniqueness and verify authentication tags.

Distinguish checksums from cryptographic authentication.

Possible integrity mechanisms include:

```text
CRC32C
Cryptographic hash
Authenticated encryption
Digital signature
Merkle root
```

A checksum can detect corruption. It cannot guarantee authenticity against an attacker.

---

# 40. Canonical Encoding
DDM must be able to map the same logical VALUE to a deterministic representation.

Canonical encoding is used for:

```text
Content hash
Deduplication
Unique index
Digital signature
Deterministic serialization
Cross-platform equality
```

Canonical rules:

- Minimal integer representation.
- Signed integer sign-extension policy.
- Deterministic field order in order-insensitive records.
- Map key ordering.
- Set element ordering.
- NaN canonicalization policy.
- Signed zero policy.
- DECIMAL trailing-zero policy.
- String normalization policy.
- Registry identity.
- Custom type identity.

Canonical hashing of cyclic graphs containing references requires a separate design.

Do not assume an ordinary recursive hash can safely hash every graph.

Keep the canonical logical hash separate from the physical binary hash.

---

# 50. WAL and Recovery
DDM DB may use write-ahead logging (WAL) based on JournalDDM.

Write-ahead rule

Before writing a change to a persistent data page, make the WAL record required for that change durable.

Acknowledge a commit only after the commit record is durable as required by the selected durability policy.

Recovery

```text
Open database
    |
Read recovery metadata
    |
Validate journal
    |
Identify relevant transactions
    |
Redo required operations
    |
Undo or discard incomplete work
    |
Restore consistency
```

Depending on the chosen algorithm, recovery may use undo/redo or copy-on-write.

Document the decisions on steal/no-steal and force/no-force buffer policies.

Consider ARIES-style recovery if appropriate.

A checkpoint may include the following information.

```text
Checkpoint LSN
Active transactions
Dirty pages
Durable state information
```

Rotate or truncate the WAL only after verifying that recovery, snapshots, and replication no longer require the old records.

Crash recovery tests must be able to interrupt the process at every possible write boundary.

---

# 51. MVCC and Concurrency
DDM DB must support multiple readers and writers.

If MVCC is implemented, each record version may carry an appropriate subset of the following metadata.

```text
BEGIN_VERSION
END_VERSION
CREATING_TRANSACTION
DELETING_TRANSACTION
PREVIOUS_VERSION_REF
```

Define snapshot visibility rules precisely.

Evaluate each isolation level separately.

```text
READ COMMITTED
SNAPSHOT ISOLATION
SERIALIZABLE
```

Distinguish snapshot isolation from serializable isolation.

Test concurrency anomalies such as write skew, phantom reads, lost updates, and dirty reads.

Concurrency mechanisms may include the following.

```text
Transaction locks
Row locks
Page latches
Index latches
Deadlock detection
Lock timeout
Version visibility
```

MVCC must allow old versions to be reclaimed.

Vacuum or garbage collection must preserve versions that active snapshots still need.

---

# 59. Performance goals
Base DDM performance measurements on actual, reproducible benchmarks.

Metrics to measure

```text
Encoded size
Metadata overhead
Encode throughput
Decode throughput
Random access latency
Sequential scan throughput
Peak RAM
Allocation count
CPU usage
Disk reads
Disk writes
Write amplification
Read amplification
Startup latency
Compression ratio
```

DDM DB benchmarks

```text
Single record insert
Batch insert
Point lookup
Range query
Update
Delete
Concurrent reads
Concurrent writes
Transaction commit
Rollback
Recovery time
Column aggregation
Index build
Compaction
```

Datasets

- Small, heterogeneous records.
- One million similar records.
- Large arbitrary-precision integers.
- STRING values with widely varying lengths.
- Repeated STRING values.
- Sparse data.
- Nested records.
- A cyclic graph.
- A large binary blob.
- Time series.
- Numeric tensor.
- Database OLTP workload.
- Database OLAP workload.

Where appropriate, compare DDM with JSON, MessagePack, CBOR, and similar serialization formats.

Consider suitable columnar formats for storage comparisons, and SQLite and suitable alternatives for database operations.

Account for differences in semantics and durability guarantees when comparing systems.

Claim a performance advantage only after running actual benchmarks.

---

# 60. Security and safe binary parsing
The DDM parser must be able to open untrusted files.

Provide safeguards against the following risks.

```text
Integer overflow
Buffer overflow
Out-of-bounds read
Out-of-bounds write
Use-after-free
Malformed header
Invalid widths
Corrupt lengths
Invalid offsets
Overlapping sections
Invalid UTF-8
Invalid type IDs
Duplicate registry IDs
Recursive nesting attacks
Cyclic reference attacks
Decompression bombs
Excessive allocation
Hash collision denial of service
Malformed bytecode
Untrusted function execution
```

Every parser must check lengths and resource limits before allocating memory.

Cycles are valid in a reference graph. Traversal and materialization algorithms must handle them safely.

The following default limits must be configurable.

```text
Maximum file size
Maximum logical value length
Maximum allocation
Maximum nesting depth
Maximum registry entries
Maximum decoded elements
Maximum decompression ratio
Maximum runtime instructions
Maximum function recursion
```

Return a clear, structured error when a limit is exceeded.

---

# 61. Error model
DDM must use a structured error system.

Example categories

```text
INVALID_MAGIC
UNSUPPORTED_VERSION
UNSUPPORTED_PROFILE
UNSUPPORTED_ENCODING
INVALID_HEADER
INVALID_WIDTH
INVALID_LENGTH
TRUNCATED_INPUT
INVALID_OFFSET
TYPE_MISMATCH
SCHEMA_VIOLATION
WIDTH_OVERFLOW
REFERENCE_ERROR
CHECKSUM_MISMATCH
RESOURCE_LIMIT
UNSUPPORTED_FEATURE
EXECUTION_DENIED
TRANSACTION_CONFLICT
DATABASE_CORRUPTION
```

Where possible, error metadata must include the following information.

```text
Error code
File offset
Section ID
Field ID
Schema ID
Expected value
Actual value
Context
```

Malformed data must never cause undefined behavior.

Distinguish parser errors, recoverable database errors, and fatal corruption errors.

---

# 62. Compatibility and versioning
Keep these version categories separate.

```text
Specification version
Profile version
Schema version
Physical layout version
Encoding version
Runtime version
Database format version
```

An older reader must be able to skip a new optional feature safely.

A reader must reject an operation that requires an unknown feature.

The specification must define the behavior for an unrecognized new Type ID.

An unknown VALUE may be preserved as opaque bytes when necessary. An application that does so must not claim to understand its contents.

The converter must never silently discard unknown fields.

Registry extensions must carry explicit framing and length information.

Use reserved IDs only for their designated purposes.

---

# 64. Test strategy
Testing DDM requires more than a handful of happy-path unit tests.

The following test categories are mandatory.

## 64.1. Golden binary vectors

Create fixed binary examples for every supported profile and encoding.

The tests must perform the following checks.

```text
Decode known bytes -> expected logical data
Encode logical data -> expected canonical bytes
Decode encoded data -> original logical data
```

Programmatically verify the offsets, counts, and LENGTH values in every hex example.

## 64.2. Integer boundary tests

Test these boundaries.

```text
127 -> 128
255 -> 256
32767 -> 32768
65535 -> 65536
16777215 -> 16777216
Maximum native unsigned value -> larger value
-128 -> -129
```

Also test arbitrary-precision integers requiring 9, 17, 33, 100, and more than 100 bytes.

## 64.3. STRING tests

```text
Empty string
ASCII
UTF-8 multibyte characters
Embedded null
Very long string
Invalid UTF-8
Fixed capacity overflow
Offset table corruption
Dictionary corruption
```

## 64.4. Collection tests

```text
Heterogeneous list
Homogeneous variable-width list
Homogeneous fixed-width list
Nested mixed list
Map with mixed values
Tuple with schema
Set uniqueness
Empty collection
Large collection
```

## 64.5. Schema tests

```text
Optional fields
Nullable fields
Missing fields
Default values
Schema evolution
Physical width growth
Unknown fields
Invalid type
Rollback after invalid mutation
```

## 64.6. Reference tests

```text
Shared object
Cyclic object
Dangling reference
Cross-section reference
Reference relocation
Duplicate identity
Deleted object
```

## 64.7. Fuzzing

Randomly mutate header, registry, descriptor, TYPE, LENGTH, OFFSET, and COUNT fields.

For malformed input, test for the following outcomes.

```text
No crash
No undefined behavior
No unchecked allocation
No out-of-bounds access
```

## 64.8. Database crash tests

Interrupt the database process at every critical write stage.

Examples

```text
After WAL append
Before WAL flush
After WAL flush
During page write
Before commit record
After commit record
During checkpoint
During compaction
During catalog update
```

After recovery, verify that committed transactions remain durable and that rollback and visibility behave correctly for incomplete transactions.

## 64.9. Concurrency tests

```text
Concurrent readers
Concurrent writers
Reader during update
Write-write conflict
Deadlock
Snapshot visibility
Index consistency
Vacuum during active snapshot
```

---

# 70. Final deliverables
The project must produce the following deliverables.

```text
Complete DDM Specification

DDM Reference Core

Safe Binary Reader and Writer

Arbitrary-Precision INT and UINT

StandardDDM

SchemaDDM

PackedDDM

All Specialized DDM Profiles or Clearly Documented Extension Points

DDM Registry System

DDM Reference System

DDM Encoding Library

DDM Storage Layer

DDM Runtime Specification and Implementation

DDM Database Engine

DDM Query Language

DDM CLI

Analyzer

Validator

Converter

Optimizer

Documentation

Examples

Binary Test Vectors

Conformance Suite

Security Tests

Fuzz Tests

Database Crash Recovery Tests

Benchmarks

Build and Release Infrastructure
```

The delivery report must state the actual status of each component.

```text
Implemented
Tested
Partially implemented
Specification only
Extension point
Not implemented
```

Never report an incomplete component as complete.

---
