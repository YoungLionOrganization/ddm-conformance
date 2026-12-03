# Teknik dayanaklar

Aşağıdaki bölümler özgün taslaktan alınmıştır. Örnek ID ve byte düzenlerinin durumu merkezi karar kaydında izlenir.

# 9. StandardDDM tam binary örneği

Aşağıdaki binary örneğini temel test vector'larından biri olarak değerlendir.

Mantıksal veri:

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

Bu örnekte:

```text
ID_WIDTH = 1
TYPE_WIDTH = 1
LENGTH_WIDTH = 2
REF_WIDTH = 1
OFFSET_WIDTH = 2
BYTE_ORDER = LITTLE_ENDIAN
```

Minimal registry entry düzeni:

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

Registry count dahil boyut 26 byte'tır.

Örnek 16 byte bootstrap header ile birlikte header boyutu:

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

Body içerisinde hiçbir field için TYPE tekrar edilmemiştir.

Body boyutu 19 byte'tır.

Toplam minimal örnek dosya boyutu:

```text
42 + 19 = 61 bytes
```

Tam örnek:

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

Bu örnek seçilen minimal header ve registry grameri için geçerlidir.

Nihai specification'da header framing değiştirilirse test vector'ları buna göre yeniden oluştur.

---


# 19. ColumnarDDM

ColumnarDDM satırları değil sütunları fiziksel olarak saklamalıdır.

Örnek veri:

```text
id       name      age
1        Ali       20
256      Ece       NULL
65536    Çağ       21
```

Mantıksal schema:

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

TYPE schema üzerinden biliniyorsa column directory içerisinde yeniden saklanması zorunlu değildir.

Self-describing column section'larında bağımsız TYPE tanımı bulunabilir. Bu durum gerekli context'e göre belirlenmelidir.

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

Gerekirse column descriptor TYPE veya TYPE_REFERENCE içerebilir.

## 19.2. UINT column

```text
TYPE = UINT
WIDTH = 3
COUNT = 3

01 00 00
00 01 00
00 00 01
```

Payload boyutu 9 byte.

TYPE ve WIDTH her VALUE için tekrarlanmaz.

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

Offset table 8 byte, STRING data 11 byte.

Toplam 19 byte.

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

Tam payload:

```text
05 14 00 15
```

NULL slot içerisindeki `00` VALUE olarak yorumlanmamalıdır.

## 19.5. Tam ColumnarDDM binary örneği

Bu örnekte bağımsız okunabilen column descriptor'ları için TYPE alanı bulunmaktadır.

Yerel encoding kodları:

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

Directory'deki her entry:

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

Toplam 64 byte.

Global header ve registry'ler dahil değildir.

Bu örneğin optimize edilmiş, schema-dependent versiyonunda TYPE alanları column directory'den de kaldırılabilir.

## 19.6. Row groups

Bir milyon kaydı tek bir column block olarak saklama zorunluluğu olmamalıdır.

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

Mantıksal column tipi bütün gruplarda UINT kalır.

Her row group kendi encoding ve compression metadata'sına sahip olabilir.

ColumnarDDM aşağıdaki özellikleri desteklemelidir:

- Column projection.
- Predicate pushdown.
- Zone maps.
- Block-level minimum ve maximum.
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

Nested LIST ve RECORD column'ları için parent-child offset, presence ve validity ilişkileri tasarlanmalıdır.

Variable-width STRING güncellemeleri bütün dosyanın yeniden yazılmasına neden olmamalıdır. Block-level replacement veya delta storage değerlendir.

---


# 36. Metadata ve VALUE overflow yönetimi

DDM içerisinde iki farklı büyüme problemi bulunur.

## 36.1. VALUE width overflow

Örneğin:

```text
UINT WIDTH = 1
VALUE = 255

ADD 1

REQUIRED WIDTH = 2
VALUE = 256
```

Çözüm profile ve width policy'ye göre belirlenmelidir.

## 36.2. Metadata width overflow

Örneğin:

```text
LENGTH_WIDTH = 1
Maximum representable length = 255
```

256 byte STRING saklamak istendiğinde LENGTH_WIDTH yetersiz kalır.

Bu durumda:

- Header migration.
- Section-specific width override.
- New segment.
- Chunking.
- Explicit alternative metadata encoding.

değerlendirilmelidir.

Global header'daki width değerinin sessizce değiştirilmesi yasaktır.

Mevcut binary veriler eski width ile parse edilmeye devam edebilmelidir.

## 36.3. Arithmetic safety

Decoder içerisinde aşağıdaki unsafe yaklaşımı kullanma:

```cpp
if (offset + length > file_size) {
    return ERROR;
}
```

Bunun yerine host tip dönüşümleri doğrulandıktan sonra subtraction-based bounds checking veya checked arithmetic kullan.

```cpp
if (offset > file_size ||
    length > file_size - offset) {
    return ERROR;
}
```

Aşağıdaki bütün işlemler kontrol edilmelidir:

```text
OFFSET + LENGTH
COUNT * WIDTH
HEADER_SIZE + BODY_SIZE
INDEX * STRIDE
SHAPE PRODUCT
ALLOCATION SIZE
DECOMPRESSION SIZE
```

Format arbitrary-precision değerleri destekleyebilir. Ancak decoder sınırsız RAM tahsis etmek zorunda değildir.

Resource limit ve format capacity ayrı kavramlar olmalıdır.

---


# 39. DDM Compression, Encryption ve Integrity

Compression, encryption ve integrity işlemleri mantıksal Type ID'den bağımsız olmalıdır.

Örnek:

```text
TYPE = STRING
ENCODING = DICTIONARY
COMPRESSION = ZSTD
ENCRYPTION = NONE
```

Codec registry oluştur.

Compression için uygun algoritmaları değerlendir:

```text
NONE
LZ4
ZSTD
DEFLATE
```

Bunların tamamı zorunlu runtime dependency olmak zorunda değildir.

Basit DDM Core sıkıştırma olmadan çalışabilmelidir.

Her compressed block:

```text
STORED_LENGTH
LOGICAL_LENGTH
COMPRESSION_CODEC
CODEC_PARAMETERS
```

taşımalıdır.

Encrypted block'lar authenticated encryption kullanmalıdır.

Key management dosya formatından bağımsız güvenlik politikalarına sahip olmalıdır.

Nonce uniqueness ve authentication tag doğrulaması sağlanmalıdır.

Checksum ile cryptographic authentication birbirine karıştırılmamalıdır.

Desteklenebilecek integrity yöntemleri:

```text
CRC32C
Cryptographic hash
Authenticated encryption
Digital signature
Merkle root
```

Checksum yalnızca bozulma tespitinde kullanılabilir; saldırgana karşı authentication garantisi vermez.

---


# 40. Canonical Encoding

DDM aynı mantıksal VALUE'nun deterministik bir representation'a dönüştürülmesini sağlayabilmelidir.

Canonical encoding aşağıdaki alanlarda kullanılır:

```text
Content hash
Deduplication
Unique index
Digital signature
Deterministic serialization
Cross-platform equality
```

Canonical kurallar:

- Minimal integer representation.
- Signed integer sign-extension policy.
- Deterministic field order, order-insensitive record'larda.
- Map key ordering.
- Set element ordering.
- NaN canonicalization policy.
- Signed zero policy.
- DECIMAL trailing-zero policy.
- String normalization policy.
- Registry identity.
- Custom type identity.

Referans içeren cyclic graph'ların canonical hashing işlemi ayrı tasarım gerektirir.

Bütün graph'ların sıradan recursive hash ile güvenli şekilde hash'lenebileceğini varsayma.

Canonical logical hash ile physical binary hash ayrı tutulmalıdır.

---


# 50. WAL ve Recovery

DDM DB JournalDDM tabanlı Write-Ahead Logging kullanabilir.

Temel kural:

Kalıcı data page'e bir değişiklik yazılmadan önce o değişikliğin gerekli WAL kaydı durable hale getirilmelidir.

Commit cevabı, seçilen durability politikası gereğince commit record durable olmadan verilmemelidir.

Recovery:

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

Seçilen recovery algoritmasına göre undo/redo veya copy-on-write tabanlı recovery kullanılabilir.

Steal/no-steal ve force/no-force buffer policy kararlarını belgeleyin.

Gerekirse ARIES benzeri recovery yaklaşımlarını değerlendir.

Checkpoint:

```text
Checkpoint LSN
Active transactions
Dirty pages
Durable state information
```

içerebilir.

WAL rotation ve truncation ancak eski kayıtların recovery, snapshot veya replication için gerekli olmadığı doğrulandıktan sonra yapılmalıdır.

Crash recovery testlerinde işlem her olası yazma sınırında kesilebilmelidir.

---


# 51. MVCC ve Concurrency

DDM DB birden fazla okuyucu ve yazıcıyı yönetebilmelidir.

MVCC uygulanacaksa her record version aşağıdaki metadata'nın uygun alt kümesini taşıyabilir:

```text
BEGIN_VERSION
END_VERSION
CREATING_TRANSACTION
DELETING_TRANSACTION
PREVIOUS_VERSION_REF
```

Snapshot visibility kuralları kesin olarak tanımlanmalıdır.

Isolation seviyelerini ayrı ayrı değerlendir:

```text
READ COMMITTED
SNAPSHOT ISOLATION
SERIALIZABLE
```

Snapshot isolation ile serializable isolation aynı şey değildir.

Write skew, phantom reads, lost update ve dirty read gibi concurrency anomalilerini test et.

Concurrency altyapısı:

```text
Transaction locks
Row locks
Page latches
Index latches
Deadlock detection
Lock timeout
Version visibility
```

içerebilir.

MVCC eski version'ların sonsuza kadar tutulmasını gerektirmemelidir.

Vacuum veya garbage collection aktif snapshot'ların ihtiyaç duyduğu version'ları korumalıdır.

---


# 59. Performans hedefleri

DDM için performans ölçümü gerçek ve tekrarlanabilir benchmark'lara dayanmalıdır.

Ölçülecek metrikler:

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

DDM DB benchmark'ları:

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

Veri setleri:

- Küçük heterojen kayıtlar.
- Bir milyon benzer record.
- Büyük arbitrary-precision integer'lar.
- Çok farklı STRING uzunlukları.
- Tekrarlanan STRING değerleri.
- Sparse data.
- Nested records.
- Cyclic graph.
- Büyük binary blob.
- Zaman serileri.
- Numeric tensor.
- Database OLTP workload.
- Database OLAP workload.

Uygun alanlarda JSON, MessagePack, CBOR ve benzer serialization formatlarıyla karşılaştırma yap.

Columnar storage için uygun columnar formatlarla, database işlemleri için SQLite ve uygun alternatiflerle karşılaştırma değerlendir.

Farklı semantik ve durability garantilerine sahip sistemleri eşitmiş gibi karşılaştırma.

Gerçek benchmark yapılmadan performans üstünlüğü iddiasında bulunma.

---


# 60. Security ve güvenli binary parsing

DDM parser güvenilmeyen dosyaları açabilmelidir.

Aşağıdaki risklere karşı koruma geliştir:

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

Her parser allocation öncesinde length ve resource limits kontrolü yapmalıdır.

Bir reference graph'ın döngü içermesi tek başına geçersiz değildir. Ancak traversal ve materialization algoritmaları döngüleri güvenli yönetmelidir.

Varsayılan limits:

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

konfigüre edilebilir olmalıdır.

Limit aşıldığında açık ve yapılandırılmış error döndürülmelidir.

---


# 61. Error model

DDM yapılandırılmış bir hata sistemi kullanmalıdır.

Örnek kategoriler:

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

Error metadata mümkün olduğunda şunları içermelidir:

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

Malformed data nedeniyle undefined behavior oluşmamalıdır.

Parser hataları, recoverable database hataları ve fatal corruption hataları ayrılmalıdır.

---


# 62. Compatibility ve versioning

Aşağıdaki version kategorilerini ayrı tut:

```text
Specification version
Profile version
Schema version
Physical layout version
Encoding version
Runtime version
Database format version
```

Yeni optional özellik eski reader tarafından güvenli biçimde atlanabilmelidir.

Unknown required feature durumunda reader işlemi reddetmelidir.

Yeni Type ID bilinmiyorsa davranış specification tarafından tanımlanmalıdır.

Gerektiğinde bilinmeyen VALUE opaque bytes olarak korunabilir; ancak uygulamanın bunu doğru şekilde yorumladığı iddia edilmemelidir.

Converter bilinmeyen alanları sessizce silmemelidir.

Registry extension'lar açık framing ve length bilgisi taşımalıdır.

Reserved ID'ler amaç dışı kullanılmamalıdır.

---


# 64. Test stratejisi

DDM için yalnızca birkaç happy-path unit test hazırlamak yeterli değildir.

Aşağıdaki test kategorileri zorunludur.

## 64.1. Golden binary vectors

Her desteklenen profil ve encoding için sabit binary örnekler oluştur.

Testler:

```text
Decode known bytes -> expected logical data
Encode logical data -> expected canonical bytes
Decode encoded data -> original logical data
```

şeklinde çalışmalıdır.

Her hex örneğinin offset, count ve LENGTH değerleri programatik olarak doğrulanmalıdır.

## 64.2. Integer boundary tests

Aşağıdaki sınırları test et:

```text
127 -> 128
255 -> 256
32767 -> 32768
65535 -> 65536
16777215 -> 16777216
Maximum native unsigned value -> larger value
-128 -> -129
```

Ayrıca 9, 17, 33, 100 ve daha fazla byte gerektiren arbitrary-precision integer'ları test et.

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

Header, registry, descriptor, TYPE, LENGTH, OFFSET ve COUNT alanlarını rastgele mutate et.

Malformed input altında:

```text
No crash
No undefined behavior
No unchecked allocation
No out-of-bounds access
```

hedeflenmelidir.

## 64.8. Database crash tests

Her kritik yazma aşamasında database process'ini kes.

Örnek:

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

Recovery sonrası committed transaction'ların durability'si ve incomplete transaction'ların uygun rollback/visibility davranışı doğrulanmalıdır.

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


# 70. Nihai teslim beklentisi

Projenin sonucunda aşağıdaki çıktılar hazırlanmalıdır:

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

Teslim raporu her bileşenin gerçek durumunu göstermelidir:

```text
Implemented
Tested
Partially implemented
Specification only
Extension point
Not implemented
```

Eksik bir bileşeni tamamlanmış gibi gösterme.

---
