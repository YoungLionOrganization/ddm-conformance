# Conformance roadmap

An initial DDM reader must handle all approved layouts of StandardDDM, SchemaDDM and PackedDDM. A passing result for one layout cannot stand in for another. The milestones below are planned. The case identifiers are proposed inventory entries. No binary corpus or run report has been published here.

## 1. Establish the fixture contract

Each fixture identifies a specification rule and revision, profile and layout revision, operation under test, input bytes, framing context, expected outcome and review status. Record byte order, effective widths, registry or schema dependencies, and resource limits whenever they affect interpretation. Distinguish a complete file from a section body or payload tested with an external descriptor. The first reader claim requires complete-file coverage.

An expected value preserves the information that governs equality, including the logical type, arbitrary-precision integer value, field identity, presence, nullability and list order. For a negative case, name the violated rule, expected error category and location when the rule fixes it. Use a positive control with a single specified change so reviewers can see what caused rejection. Independently derive the result and check all lengths, counts and offsets before approving a vector. The reference writer alone cannot establish the expectation.

**Exit evidence.** Publish a manifest revision, candidate and approved case lists, byte digests, rule references and review notes. Link deferred cases to the open decision that prevents approval. The draft header and example IDs stay tied to their original assumptions until the specification resolves them.

## 2. Cover every mandatory reader layout

The inventory separates root framing, element framing and record layout. Rows describe test designs. They do not allocate wire identifiers. Every row needs an accepted and a rejected input plus an independent decode expectation.

### StandardDDM

| Case family | Positive evidence | Negative control |
| --- | --- | --- |
| STD-FIELD | Decode the registry-typed field root and verify all three typed values in the 61-byte draft example | Remove the last value byte while retaining its length |
| STD-LIST | Decode a list root using its descriptor and bounded payload | Declare a count that exceeds the available items |
| STD-MIXED | Decode both bounded sections of a mixed root, including an empty section | Extend one section across the next section boundary |
| STD-HET | Decode a heterogeneous list with an unsigned integer, a UTF-8 string and a signed integer | End an item before its declared length |
| STD-VAR | Decode homogeneous variable-width integers from individual lengths and a common type | Truncate a multi-byte element |
| STD-FIX | Decode homogeneous fixed-width integers with a shared width, including a 3-byte value | Supply fewer bytes than count times width |
| STD-OFF | Decode an offset-indexed homogeneous list with an empty and a multibyte string | Decrease a later offset |
| STD-ADAPT | Decode a homogeneous list across blocks of different widths | Give a block a count inconsistent with its framed payload |
| STD-SEQ | Decode a schema-record sequence through its shared schema | Reference a mandatory schema that cannot be resolved |

Add nested containers, bounded unknown optional fields, maps with independent key/value descriptors, set uniqueness and position-typed tuples. An ordered mixed layout needs a distinct case if the specification adopts a discriminator. The existing mixed-root case requires separately framed field and list sections. See source sections 8–10 and 15.

### SchemaDDM

| Case family | Positive evidence | Negative control |
| --- | --- | --- |
| SCH-FIX | Decode adjacent fixed-width records using schema offsets | Truncate the last record |
| SCH-VAR | Read a variable-width field followed by another record | Let the first field length cross its record boundary |
| SCH-TAIL | Read the fixed prefix and locate each variable tail entry | Point an entry outside the bounded tail |
| SCH-OFF | Resolve offset-indexed fields, including an empty value | Provide an offset outside its data area |
| SCH-NULL | Distinguish a present null from a present zero or empty value | Truncate the validity bitmap required for the declared field count |
| SCH-OPT | Decode omitted, explicitly present and defaulted optional fields | Set a presence bit for a value requiring bytes, then omit those bytes |
| SCH-HYBRID | Resolve a declared dynamic field using its discriminator alongside fixed fields | Use a discriminator outside the field's admitted variants |
| SCH-VER | Read two physical layout revisions of the same logical schema | Select a required layout revision the reader does not support |

Exercise inline length, offset table, fixed capacity and overflow reference for applicable variable fields. Verify bounds at maximum inline capacity, target identity for overflow references, and preservation of schema field IDs across migration. Keep omitted input distinguishable from a default materialized by an application. See source sections 11, 12 and 16.

### PackedDDM

| Case family | Positive evidence | Negative control |
| --- | --- | --- |
| PCK-FIX | Read all four 3-byte integers and independently index the final element | Truncate the last stride |
| PCK-VAR | Decode successive 1-, 2- and 3-byte values with one element type | Declare a final length larger than the remaining section |
| PCK-ADAPT | Decode a boundary pair on opposite sides of a block-width change | Let a block payload end before its declared element count |
| PCK-REC | Index the second fixed record and check each field using schema offsets | Use a required field extent that exceeds the record stride |

Verify count zero when allowed, exact-end access, non-native widths and checked count/stride arithmetic. For random access, compare an indexed read with the same element in an independent full decode. See source section 17.

**Exit evidence.** Map every layout rule to reviewed complete-file case IDs, positive and negative results, and a reader build. Report successes, failures and missing evidence separately for each profile. A missing required layout keeps that profile claim open. ContainerDDM and mixed-profile file claims depend on a separate decision.

## 3. Freeze compatibility expectations

Build a reader-by-producer matrix for each supported specification, profile and physical layout revision. Include old producer/new reader and new producer/old reader cases. State what each reader declares for its schema, encodings, optional features and resource limits. Test a framed optional extension between known values to prove that the following value remains readable. Change the feature to required and expect rejection by a reader that lacks it. Give an unknown optional type an opaque preservation expectation only where the specification permits it.

For a converter, check unknown-field retention, identity and exact opaque payload bytes where preservation is required. For canonical writer checks, compare exact bytes only against an approved canonical rule. For ordinary reader/writer interoperability, compare typed values. A passing same-implementation round trip is insufficient evidence for an independent reader claim. Keep writer scope open until the specification resolves it.

**Exit evidence.** Publish each direction, case, expected outcome, observed outcome and applicable version combination. Record an unsupported required revision as successful rejection only when rejection is the case's expected result.

## 4. Publish reproducible evidence

A run report identifies the fixture release and digest, specification revision, implementation commit, platform, build settings, adapter version, configured limits and invocation. Record a case ID and actual result for each attempted operation. Distinguish a passed assertion, a failed assertion, an unexpected process exit, a skipped case and an unexecuted case. Attach stable result links, the reviewer and open incompatibilities to the milestone.

Retain minimized regression inputs from defensive fuzz testing with the seed, fixture revision and affected component. Link database recovery results to the durability policy, interruption boundary and expected committed state. Runtime evidence must identify its verifier and instruction/budget settings. Report those component results independently of binary profile acceptance. Benchmark records identify the data, hardware, measurement method and units separately from conformance results.

**Exit evidence.** A reviewer can obtain the pinned input and implementation, rerun the recorded command and explain any differences. A release summary links the three reader results, writer scope if defined, compatibility matrix and outstanding issues. Link prerequisite milestones in the pull request when later results depend on earlier grammar or corpus decisions.
