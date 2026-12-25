// SPDX-License-Identifier: LGPL-3.0-only

#include "ddm/blocks.hpp"
#include "ddm/blob_stream.hpp"
#include "ddm/compression.hpp"
#include "ddm/document.hpp"
#include "ddm/lazy.hpp"
#include "ddm/mapped_edit.hpp"
#include "ddm/revisions.hpp"
#include "ddm/schema.hpp"
#include "ddm/storage.hpp"
#include "ddm/writer.hpp"

#include <array>
#include <charconv>
#include <fstream>
#include <iomanip>
#include <iterator>
#include <iostream>
#include <sstream>
#include <string_view>

namespace {

using namespace ddm;
using B = std::byte;

std::optional<std::uint64_t> number(std::string_view text) {
    std::uint64_t value = 0;
    const auto [ptr, error] = std::from_chars(text.begin(), text.end(), value);
    return error == std::errc{} && ptr == text.end() ? std::optional{value} : std::nullopt;
}

int error(const DocumentError& problem) {
    std::string_view name = "unexpected_error";
    switch (problem.code) {
        case DocumentErrorCode::io_error: name = "io_error"; break;
        case DocumentErrorCode::truncated_input: name = "truncated_input"; break;
        case DocumentErrorCode::invalid_magic: name = "invalid_magic"; break;
        case DocumentErrorCode::invalid_width: name = "invalid_width"; break;
        case DocumentErrorCode::unsupported_feature: name = "unsupported_feature"; break;
        case DocumentErrorCode::invalid_structure: name = "invalid_structure"; break;
        case DocumentErrorCode::invalid_utf8: name = "invalid_utf8"; break;
        case DocumentErrorCode::provider_unavailable: name = "provider_unavailable"; break;
        case DocumentErrorCode::key_unavailable: name = "key_unavailable"; break;
        case DocumentErrorCode::durability_uncertain: name = "durability_uncertain"; break;
        case DocumentErrorCode::constraint_violation: name = "constraint_violation"; break;
        case DocumentErrorCode::destination_exists: name = "destination_exists"; break;
        case DocumentErrorCode::integrity_failure: name = "integrity_failure"; break;
        case DocumentErrorCode::resource_limit: name = "resource_limit"; break;
        case DocumentErrorCode::cancelled: name = "cancelled"; break;
        case DocumentErrorCode::conflict: name = "conflict"; break;
    }
    std::cerr << name << " at byte " << problem.offset;
    if (problem.field_id) {
        std::cerr << " in field " << *problem.field_id;
    }
    std::cerr << '\n';
    return 1;
}

void hex(std::span<const B> bytes) {
    for (std::size_t i = 0; i < bytes.size(); ++i) {
        if (i != 0) {
            std::cout << ' ';
        }
        std::cout << std::hex << std::setfill('0') << std::setw(2) << std::to_integer<unsigned>(bytes[i]);
    }
    std::cout << '\n';
}

DocumentResult<std::vector<B>> custom_canonical(const std::filesystem::path& path) {
    const auto opened = DocumentReader::open_file(path);
    if (const auto* problem = std::get_if<DocumentError>(&opened)) {
        return *problem;
    }
    const auto& reader = std::get<DocumentReader>(opened);
    const auto result = reader.field(1);
    if (const auto* problem = std::get_if<DocumentError>(&result)) {
        return *problem;
    }
    const auto& field = std::get<std::optional<FieldValue>>(result);
    if (!field || !reader.type_definition(static_cast<unsigned>(field->type))) {
        return DocumentError{DocumentErrorCode::invalid_structure, 0, 1};
    }
    return reader.canonical_bytes(*field);
}

DocumentResult<std::vector<B>> standard_example() {
    constexpr std::string_view name = "Ali";
    constexpr std::string_view scope = "read";
    constexpr std::array age{B{20}};
    const std::array fields{
        StandardField{1, "name", ValueType::string, std::as_bytes(std::span{name})},
        StandardField{2, "age", ValueType::unsigned_integer, age},
        StandardField{3, "scope", ValueType::string, std::as_bytes(std::span{scope})},
    };
    return encode_standard_fields_v1_1(fields, {}, {1, 1, 2, 1, 2});
}

DocumentResult<std::vector<B>> packed_example() {
    constexpr std::array words{
        std::array{B{10}, B{0}, B{0}}, std::array{B{20}, B{0}, B{0}},
        std::array{B{0}, B{1}, B{0}}, std::array{B{0}, B{0}, B{1}},
    };
    constexpr auto type = ValueType::unsigned_integer;
    const std::array values{RecordValueInput{type, words[0]}, RecordValueInput{type, words[1]},
                            RecordValueInput{type, words[2]}, RecordValueInput{type, words[3]}};
    return encode_sequence(Profile::packed, SequenceLayout::fixed, type, values, {1, 1, 1, 1, 1});
}

DocumentResult<std::vector<B>> schema_example() {
    constexpr std::array zero{B{0}, B{0}};
    const std::array fields{
        SchemaFieldInput{4, ValueType::unsigned_integer, 2, true},
        SchemaFieldInput{6, ValueType::string, 0, false, true},
    };
    const std::array first{std::optional<RecordValueInput>{},
                           std::optional{RecordValueInput{ValueType::string, {}}}};
    const std::array second{std::optional{RecordValueInput{ValueType::unsigned_integer, zero}},
                            std::optional{RecordValueInput{ValueType::null, {}}}};
    const std::array rows{RecordInput{first}, RecordInput{second}};
    return encode_schema_records({7, 1}, fields, rows, SchemaLayout::presence_without_defaults, {1, 1, 1, 1, 1});
}

DocumentResult<std::vector<B>> container_example(const std::filesystem::path& golden) {
    std::array<B, 84> bytes{};
    std::ifstream input(golden, std::ios::binary);
    if (!input.read(reinterpret_cast<char*>(bytes.data()), static_cast<std::streamsize>(bytes.size())) ||
        input.peek() != std::char_traits<char>::eof()) {
        return DocumentError{DocumentErrorCode::io_error, 0, std::nullopt};
    }
    // Child slices come from the independent fixture's known directory,
    // without opening it with Core to derive the expected layout.
    const auto body = std::span<const B>(bytes);
    const std::array sections{
        ContainerSection{1, 1, true, body.subspan(33, 25)},
        ContainerSection{2, 3, true, body.subspan(58, 25)},
        ContainerSection{3, 255, false, body.subspan(83, 1)},
    };
    return encode_container(sections, 255);
}

int write_example(const std::filesystem::path& output, const DocumentResult<std::vector<B>>& encoded) {
    if (const auto* problem = std::get_if<DocumentError>(&encoded)) {
        return error(*problem);
    }
    const auto& bytes = std::get<std::vector<B>>(encoded);
    std::ofstream stream(output, std::ios::binary);
    stream.write(reinterpret_cast<const char*>(bytes.data()), static_cast<std::streamsize>(bytes.size()));
    stream.close();
    return stream ? 0 : 1;
}

int read_delta(const std::filesystem::path& source) {
    const auto opened = DocumentReader::open_file(source);
    if (const auto* problem = std::get_if<DocumentError>(&opened)) {
        return error(*problem);
    }
    const auto& reader = std::get<DocumentReader>(opened);
    const auto info = reader.delta_info();
    if (!info) {
        return 2;
    }
    std::cout << info->base_bytes << ' ' << info->target_bytes << '\n';
    hex(info->base_digest);
    hex(info->target_digest);
    const auto count = reader.info().entry_count;
    for (std::uint64_t i = 0; i <= count; ++i) {
        const auto result = reader.delta_edit(i);
        if (const auto* problem = std::get_if<DocumentError>(&result)) {
            return error(*problem);
        }
        const auto& edit = std::get<std::optional<StoredDeltaEdit>>(result);
        if (!edit) {
            return i == count ? 0 : 2;
        }
        std::cout << std::dec << edit->offset << ' ' << edit->remove_bytes << ' ' << edit->inserted.size() << '\n';
        hex(edit->inserted);
    }
    return 2;
}

int write_delta(std::string_view mode, const std::filesystem::path& output) {
    // SHA-256 of the two complete 25-byte documents in snapshot-delta.md.
    constexpr DeltaInfo info{25, 25,
        {B{0xff}, B{0x70}, B{0x9b}, B{0xf9}, B{0x4a}, B{0x89}, B{0x53}, B{0x2f},
            B{0x5b}, B{0x3e}, B{0x25}, B{0x42}, B{0x37}, B{0x9d}, B{0x2a}, B{0xc3},
            B{0x72}, B{0x55}, B{0xc2}, B{0x28}, B{0x5c}, B{0x11}, B{0xe9}, B{0x88},
            B{0x96}, B{0xed}, B{0x9c}, B{0x8c}, B{0x64}, B{0x8f}, B{0x3f}, B{0xd4}},
        {B{0x53}, B{0x44}, B{0x4d}, B{0x93}, B{0x48}, B{0x8a}, B{0xc6}, B{0x92},
            B{0x73}, B{0x5e}, B{0x62}, B{0x82}, B{0x2b}, B{0xba}, B{0x90}, B{0xc4},
            B{0x82}, B{0xf9}, B{0x86}, B{0x74}, B{0x36}, B{0x6b}, B{0x03}, B{0x49},
            B{0xdd}, B{0x73}, B{0x7b}, B{0x59}, B{0xdf}, B{0xa5}, B{0xf5}, B{0x64}}};
    constexpr std::array width{B{1}};
    constexpr std::array value{B{21}};
    if (mode == "split" || mode == "overlap") {
        std::array edits{DeltaEdit{23, 0, width}, DeltaEdit{23, 0, value}, DeltaEdit{23, 2, {}}};
        if (mode == "overlap") {
            edits[0].remove_bytes = 1;
            edits[2].remove_bytes = 1;
        }
        return write_example(output, encode_delta_document(info, edits, 255));
    }
    if (mode != "replace" && mode != "short") {
        return 2;
    }
    const std::array edits{DeltaEdit{24, 1, value}};
    return write_example(output, encode_delta_document(info, edits, mode == "short" ? 88 : 89));
}

int write_list(std::string_view command, std::string_view key, const std::filesystem::path& output) {
    if (key.size() != 1 || key.front() < '0' || key.front() > '5') {
        return 2;
    }
    constexpr MetadataWidths widths{3, 3, 3, 3, 3};
    const std::array text{B{0x41}, B{0x42}, command == "list-invalid" ? B{0xff} : B{0x43}};
    const std::array items{RecordValueInput{ValueType::string, text}};
    const auto count = command == "list-empty" ? 0U : 1U;
    if (key == "5") {
        const std::array fields{SchemaFieldInput{4, ValueType::string, 3}};
        const std::array cells{std::optional{items[0]}};
        const std::array rows{RecordInput{cells}};
        return write_example(output, encode_record_sequence(Profile::standard, {7, 1}, fields,
            std::span{rows}.first(count), SchemaLayout::inline_fields, widths));
    }
    return write_example(output, encode_sequence(Profile::standard,
        static_cast<SequenceLayout>(key.front() - '0'), ValueType::string,
        std::span{items}.first(count), widths));
}

int write_schema_boundary(std::string_view command, std::string_view key,
                          const std::filesystem::path& output) {
    const std::size_t width = key.ends_with("-1") ? 1 : key.ends_with("-8") ? 8 : 0;
    if (!width) {
        return 2;
    }
    key.remove_suffix(2);
    using enum SchemaLayout;
    SchemaLayout mode;
    if (key == "fixed" || key == "inline") {
        mode = inline_fields;
    } else if (key == "nullable") {
        mode = presence_without_defaults;
    } else if (key == "defaults") {
        mode = presence;
    } else if (key == "offsets") {
        mode = offset_tail;
    } else if (key == "capacity") {
        mode = capacity;
    } else if (key == "hybrid") {
        mode = hybrid_capacity;
    } else {
        return 2;
    }
    const bool slots = mode == capacity || mode == hybrid_capacity;
    const std::size_t string_width = key == "fixed" ? 2 : slots ? 1 : 0;
    const std::array fields{
        SchemaFieldInput{4, ValueType::unsigned_integer, 1},
        SchemaFieldInput{command == "schema-duplicate" ? 4u : 6u, ValueType::string,
                         string_width, false, false, {}, slots},
    };
    constexpr std::array number{B{42}};
    constexpr std::array text{B{0x41}, B{0x42}};
    const std::array row{
        std::optional{RecordValueInput{ValueType::unsigned_integer, number}},
        std::optional{RecordValueInput{ValueType::string, text}},
    };
    const std::array records{RecordInput{row}};
    const auto batch = std::span{records}.first(command == "schema-empty" ? 0 : 1);
    return write_example(output, encode_schema_records({7, 1}, fields, batch, mode,
        {width, width, width, width, width}));
}

int migrate_nullable_schema(std::string_view command, const std::filesystem::path& source,
                            const std::filesystem::path& output) {
    const auto opened = DocumentReader::open_file(source);
    if (const auto* problem = std::get_if<DocumentError>(&opened)) {
        return error(*problem);
    }
    const std::array fields{
        SchemaFieldInput{6, ValueType::string, 0, false, true},
        SchemaFieldInput{4, ValueType::unsigned_integer, 3, true},
        SchemaFieldInput{9, ValueType::boolean, 1, true},
    };
    if (command != "migrate-nullable-schema") {
        const auto count = command == "preview-dropped-id" ? 1U : 3U;
        const auto result = preview_schema_migration(std::get<DocumentReader>(opened),
            {7, 2}, std::span{fields}.first(count), SchemaLayout::presence, {1, 1, 1, 1, 1});
        if (const auto* problem = std::get_if<DocumentError>(&result)) {
            return error(*problem);
        }
        const auto& plan = std::get<SchemaMigrationReport>(result);
        std::cout << plan.source_bytes << " -> " << plan.target_bytes << " bytes, "
                  << plan.rows << " rows, " << plan.retained_fields << " retained, "
                  << plan.added_fields << " added, " << plan.missing_cells << " missing, "
                  << plan.missing_with_default << " defaulted, " << plan.explicit_nulls << " null\n";
        return 0;
    }
    return write_example(output, migrate_schema_records(std::get<DocumentReader>(opened),
        {7, 2}, fields, SchemaLayout::presence, {1, 1, 1, 1, 1}));
}

int write_block_manifest(const std::filesystem::path& source, const std::filesystem::path& output,
                         bool streaming) {
    const auto directory = output.parent_path() / "block-store";
    if (!std::filesystem::create_directory(directory)) {
        return 1;
    }
    const auto store_memory = [&]() -> DocumentResult<BlockSnapshot> {
        std::array<B, 25> bytes{};
        std::ifstream input(source, std::ios::binary);
        if (!input.read(reinterpret_cast<char*>(bytes.data()), static_cast<std::streamsize>(bytes.size())) ||
            input.peek() != std::char_traits<char>::eof()) {
            return DocumentError{DocumentErrorCode::io_error, 0, std::nullopt};
        }
        return store_block_snapshot(directory, bytes, 8);
    };
    const auto stored = streaming ? store_block_snapshot_file(directory, source, 8) : store_memory();
    if (const auto* problem = std::get_if<DocumentError>(&stored)) {
        return error(*problem);
    }
    return write_example(output, encode_block_manifest(std::get<BlockSnapshot>(stored)));
}

std::vector<B> read_example(const std::filesystem::path& source) {
    std::ifstream input(source, std::ios::binary);
    const std::vector<char> raw{std::istreambuf_iterator<char>(input), std::istreambuf_iterator<char>()};
    const auto bytes = std::as_bytes(std::span{raw});
    return {bytes.begin(), bytes.end()};
}

int reuse_blocks(const std::filesystem::path& source, const std::filesystem::path& output) {
    const auto directory = output.parent_path() / "reused-blocks";
    if (!std::filesystem::create_directory(directory)) {
        return 2;
    }
    const auto count = [&] {
        return std::distance(std::filesystem::directory_iterator(directory),
                             std::filesystem::directory_iterator{});
    };
    const auto captured = store_block_snapshot(directory, read_example(source), 1);
    if (const auto* problem = std::get_if<DocumentError>(&captured)) {
        return error(*problem);
    }
    const auto first = count();
    const auto replay = store_block_snapshot_file(directory, source, 1);
    if (const auto* problem = std::get_if<DocumentError>(&replay)) {
        return error(*problem);
    }
    const auto& original = std::get<BlockSnapshot>(captured);
    const auto& snapshot = std::get<BlockSnapshot>(replay);
    if (snapshot.blocks != original.blocks || snapshot.merkle != original.merkle) {
        return 2;
    }
    if (const auto problem = restore_block_snapshot(directory, snapshot, output)) {
        return error(*problem);
    }
    std::cout << snapshot.blocks.size() << ' ' << first << ' ' << count() << '\n';
    hex(snapshot.merkle);
    return 0;
}

// Seed an isolated store from the independent base fixture and its pinned IDs.
// Do not derive file names from the decoder being checked.
int verify_blocks(std::string_view mode, const std::filesystem::path& manifest,
                  const std::filesystem::path& source, const std::filesystem::path& output) {
    const auto decoded = decode_block_manifest(read_example(manifest));
    if (const auto* problem = std::get_if<DocumentError>(&decoded)) {
        return error(*problem);
    }
    constexpr std::array ids{
        "862c523004c6633b3489349969931bade6b4aaa3ed550631ab54444dfff8d075.ddm-block",
        "9f13d0e9c16c26a41c1bbc1f2e57e711e05d65e8ae074b69b9973686bfeb28e6.ddm-block",
        "03d6d7cd5244ae131c6a6348d55ce21b0d1eb6c3efe9cbd8a43f4ce1b73ce996.ddm-block",
        "83891d7fe85c33e52c8b4e5814c92fb6a3b9467299200538a6babaa8b452d879.ddm-block"
    };
    auto base = read_example(source);
    const auto directory = output.parent_path() / "fixture-blocks";
    if (base.size() != 25 || !std::filesystem::create_directory(directory)) {
        return 2;
    }
    if (mode == "corrupt" || mode == "corrupt-reuse") {
        base.back() ^= B{1};
    } else if (mode != "complete" && mode != "missing") {
        return 2;
    }
    for (std::size_t i = 0; i < ids.size(); ++i) {
        const bool last = i + 1 == ids.size();
        if (last && mode == "missing") {
            break;
        }
        std::ofstream file(directory / ids[i], std::ios::binary);
        file.write(reinterpret_cast<const char*>(base.data() + 8 * i), last ? 1 : 8);
        file.close();
        if (!file) {
            return 2;
        }
    }
    if (mode == "corrupt-reuse") {
        const auto replay = store_block_snapshot_file(directory, source, 8);
        if (read_example(directory / ids.back()) != std::vector<B>{base.back()}) {
            return 2;
        }
        if (const auto* problem = std::get_if<DocumentError>(&replay)) {
            return error(*problem);
        }
        return 2;
    }
    if (const auto problem = restore_block_snapshot(directory, std::get<BlockSnapshot>(decoded), output)) {
        return error(*problem);
    }
    return 0;
}

constexpr SchemaCatalogKey catalog_key{{23, 4}, 8, 1};

int catalog_example(const std::filesystem::path& source, const std::filesystem::path& output, bool write) {
    const auto directory = source.parent_path() / "schema-store";
    if (!std::filesystem::create_directory(directory)) {
        return 2;
    }
    const auto entry = directory / "schema-23-4-8-1.ddm";
    if (write) {
        if (const auto problem = publish_schema_layout(directory, catalog_key, read_example(source), 255)) {
            return error(*problem);
        }
        return std::filesystem::copy_file(entry, output) ? 0 : 2;
    }
    if (!std::filesystem::copy_file(source, entry)) {
        return 2;
    }
    const auto opened = open_schema_layout(directory, catalog_key);
    if (const auto* problem = std::get_if<DocumentError>(&opened)) {
        return error(*problem);
    }
    const auto& reader = std::get<std::optional<DocumentReader>>(opened);
    if (!reader) {
        return 3;
    }
    const auto layout = reader->schema_layout();
    std::cout << layout->logical.id << ' ' << layout->logical.revision << ' '
              << static_cast<unsigned>(layout->mode) << ' ' << reader->info().entry_count << '\n';
    return 0;
}

int mapped_field(const std::filesystem::path& path, std::uint64_t id) {
    std::optional<FieldValueView> view;
    {
        const auto opened = DocumentReader::open_mapped(path);
        if (const auto* problem = std::get_if<DocumentError>(&opened)) {
            return error(*problem);
        }
        const auto& reader = std::get<DocumentReader>(opened);
        const auto selected = reader.field_view(id);
        if (const auto* problem = std::get_if<DocumentError>(&selected)) {
            return error(*problem);
        }
        view = std::get<std::optional<FieldValueView>>(selected);
#ifdef DDM_DISABLE_MMAP
        constexpr bool expected_mapping = false;
#else
        constexpr bool expected_mapping = true;
#endif
        if (reader.is_mapped() != expected_mapping) {
            std::cerr << "unexpected file backing\n";
            return 2;
        }
    }
    if (!view) {
        return 3;
    }
    hex(view->payload.bytes());
    return 0;
}

int mapped_edit(std::string_view mode, const std::filesystem::path& path,
                const std::filesystem::path& output) {
    std::optional<ByteView> retained;
    {
        const auto opened = DocumentReader::open_mapped(path);
        if (const auto* problem = std::get_if<DocumentError>(&opened)) {
            return error(*problem);
        }
        const auto view = std::get<DocumentReader>(opened).byte_view(54, 7);
        if (const auto* problem = std::get_if<DocumentError>(&view)) {
            return error(*problem);
        }
        retained = std::get<ByteView>(view).subview(3, 4);
    }
    auto opened = MappedEdit::open(path, 62);
    if (const auto* problem = std::get_if<DocumentError>(&opened)) {
        return error(*problem);
    }
    auto& edit = std::get<MappedEdit>(opened);
    if (!retained || edit.bytes().size() != 61) {
        return 2;
    }
    if (mode == "mapped-invalid") {
        edit.bytes().back() = B{0xff};
    } else {
        if (const auto problem = edit.resize(mode == "mapped-overflow" ? 63 : 62)) {
            if (edit.bytes().size() != 61) {
                return 2;
            }
            hex(edit.bytes().last(4));
            return error(*problem);
        }
        edit.bytes()[55] = B{5};
        edit.bytes().back() = B{0x21};
    }
    const auto problem = edit.publish(output);
    hex(retained->bytes());
    return problem ? error(*problem) : 0;
}

int lazy_field(const DocumentReader& reader, std::size_t budget, bool clear) {
    const LazyReader lazy(reader, {LazyCachePolicy::lru, budget, false});
    for (int i = 0; i < 2; ++i) {
        const auto selected = lazy.field(1);
        if (const auto* problem = std::get_if<DocumentError>(&selected)) {
            return error(*problem);
        }
        const auto& value = std::get<std::optional<FieldValue>>(selected);
        if (!value || value->type != ValueType::string) {
            return 2;
        }
        hex(value->bytes);
        if (clear && i == 0) {
            const auto alias = lazy;
            alias.clear_cache();
            if (lazy.stats().entries || lazy.stats().bytes) {
                return 2;
            }
        }
    }
    const auto stats = lazy.stats();
    std::cout << std::dec << stats.hits << ' ' << stats.misses << ' ' << stats.entries
              << ' ' << (stats.bytes <= budget) << '\n';
    return 0;
}

int lazy_list(const DocumentReader& reader) {
    constexpr std::size_t cache_budget = 4096;
    const LazyReader lazy(reader, {LazyCachePolicy::lru, cache_budget, true});
    for (std::uint64_t i = 0; i < 3; ++i) {
        const auto selected = lazy.at(i);
        if (const auto* problem = std::get_if<DocumentError>(&selected)) {
            return error(*problem);
        }
        const auto& value = std::get<std::optional<FieldValue>>(selected);
        if (!value) {
            return 3;
        }
        hex(value->bytes);
    }
    const auto stats = lazy.stats();
    std::cout << std::dec << stats.hits << ' ' << stats.misses << ' ' << stats.prefetched
              << ' ' << (stats.bytes <= cache_budget) << '\n';
    return 0;
}

}  // namespace

int main(int argc, char** argv) {
    if (argc == 2 && std::string_view(argv[1]) == "providers") {
        std::cout << std::boolalpha
                  << "{\"openssl\":" << ddm::aes_gcm_available()
                  << ",\"zstd\":" << ddm::zstd_available()
                  << ",\"lz4\":" << ddm::lz4_available()
                  << ",\"deflate\":" << ddm::deflate_available() << "}\n";
        return 0;
    }
    if (argc == 6 && std::string_view(argv[1]) == "verify-block-manifest") {
        return verify_blocks(argv[2], argv[3], argv[4], argv[5]);
    }
    if (argc < 3 || argc > 4) {
        return 2;
    }
    const std::string_view command = argv[1];
    if (argc == 4 && command == "blob-chunks-count-overflow") {
        const std::array<std::byte, 254> zeros{};
        const auto problem = splice_blob_chunks_file(argv[2], argv[3], 2, 0, zeros, 1);
        return problem ? error(*problem) : 0;
    }
    if (argc == 4 && command.starts_with("blob-chunks-")) {
        constexpr std::string_view xyz = "XYZ";
        auto replacement = std::as_bytes(std::span{xyz});
        std::uint64_t first = 1;
        std::uint64_t remove = 1;
        if (command == "blob-chunks-append") {
            first = 2;
            remove = 0;
        } else if (command == "blob-chunks-insert") {
            remove = 0;
        } else if (command == "blob-chunks-remove") {
            replacement = {};
        } else if (command == "blob-chunks-overflow") {
            remove = UINT64_MAX;
        } else if (command != "blob-chunks-replace") {
            return 2;
        }
        const auto problem = splice_blob_chunks_file(argv[2], argv[3], first, remove, replacement);
        return problem ? error(*problem) : 0;
    }
    if (argc == 4 && command.starts_with("blob-splice-")) {
        constexpr std::string_view xyz = "XYZ";
        auto replacement = std::as_bytes(std::span{xyz});
        std::uint64_t start = 7;
        std::uint64_t remove = 5;
        std::uint64_t limit = 255;
        if (command == "blob-splice-append" || command == "blob-splice-short") {
            start = 18;
            remove = 0;
            limit = command == "blob-splice-short" ? 60 : 61;
        } else if (command == "blob-splice-truncate") {
            start = 8;
            remove = 10;
            replacement = {};
        } else if (command == "blob-splice-erase") {
            start = 0;
            remove = 18;
            replacement = {};
        } else if (command != "blob-splice-cross") {
            return 2;
        }
        const auto problem = splice_blob_file(argv[2], argv[3], start, remove, replacement, 9, limit);
        return problem ? error(*problem) : 0;
    }
    if (argc == 3 && command == "read-delta") {
        return read_delta(argv[2]);
    }
    if (argc == 4 && command == "write-delta") {
        return write_delta(argv[2], argv[3]);
    }
    if (argc == 3 && (command == "read-block-manifest" || command == "read-three-blocks")) {
        const auto decoded = decode_block_manifest(read_example(argv[2]),
                                                   command == "read-three-blocks" ? 3 : 100'000);
        if (const auto* problem = std::get_if<DocumentError>(&decoded)) {
            return error(*problem);
        }
        const auto& snapshot = std::get<BlockSnapshot>(decoded);
        std::cout << snapshot.logical_bytes << ' ' << snapshot.block_bytes << ' ' << snapshot.blocks.size() << '\n';
        hex(snapshot.merkle);
        for (const auto& id : snapshot.blocks) {
            hex(id);
        }
        return 0;
    }
    if (argc == 4 && (command == "list-one" || command == "list-empty" || command == "list-invalid")) {
        return write_list(command, argv[2], argv[3]);
    }
    if (argc == 4 && (command == "uint-choice" || command == "uint-short")) {
        constexpr std::array<std::uint64_t, 4> values{1, 1, 256, 7};
        const std::string_view key = argv[2];
        std::optional<PackedUIntLayout> requested;
        if (key != "auto") {
            if (key.size() != 1 || std::string_view("1278").find(key.front()) == std::string_view::npos) {
                return 2;
            }
            requested = static_cast<PackedUIntLayout>(key.front() - '0');
        }
        const auto size = key == "7" ? 31U : key == "1" || key == "2" ? 29U : 26U;
        auto result = encode_packed_uint(values, command == "uint-short" ? size - 1 : size, {}, {}, requested);
        if (const auto* problem = std::get_if<DocumentError>(&result)) {
            return error(*problem);
        }
        auto& encoded = std::get<EncodedPackedUInt>(result);
        const auto& plan = encoded.plan;
        std::cout << static_cast<unsigned>(plan.layout) << ' ' << plan.variable_bytes << ' '
                  << plan.fixed_bytes << ' ' << plan.run_length_bytes << ' ' << plan.bit_packed_bytes << '\n';
        return write_example(argv[3], std::move(encoded.bytes));
    }
    if (argc == 3 && (command == "require-4" || command == "less-6-4")) {
        const auto opened = DocumentReader::open_file(argv[2]);
        if (const auto* problem = std::get_if<DocumentError>(&opened)) {
            return error(*problem);
        }
        const auto& reader = std::get<DocumentReader>(opened);
        const auto relation = command == "require-4" ? SchemaRelation::requires_present : SchemaRelation::less;
        for (std::uint64_t row = 0; row < reader.info().entry_count; ++row) {
            if (const auto problem = validate_schema_relation(reader, row, {6, relation, 4})) {
                if (problem->path.field_id && problem->path.logical_index) {
                    std::cout << "row " << *problem->path.logical_index << " field "
                              << *problem->path.field_id << '\n';
                }
                return error(*problem);
            }
        }
        return 0;
    }
    if (argc == 3 && (command == "visit-map" || command == "visit-sections" ||
                      command == "first-section" || command == "visit-chunks" || command == "first-chunk")) {
        const auto opened = DocumentReader::open_file(argv[2]);
        if (const auto* problem = std::get_if<DocumentError>(&opened)) {
            return error(*problem);
        }
        const auto& reader = std::get<DocumentReader>(opened);
        if (command == "visit-map") {
            const auto field = reader.field(1);
            if (const auto* problem = std::get_if<DocumentError>(&field)) {
                return error(*problem);
            }
            const auto& value = std::get<std::optional<FieldValue>>(field);
            if (!value || value->type != ValueType::map) {
                return 2;
            }
            const auto problem = reader.visit_map({value->type, value->bytes}, [](auto index, const auto& pair) {
                std::cout << std::dec << index << ' ' << static_cast<unsigned>(pair.key.type) << ' ';
                hex(pair.key.bytes);
                std::cout << std::dec << static_cast<unsigned>(pair.value.type) << ' ';
                hex(pair.value.bytes);
                return true;
            });
            return problem ? error(*problem) : 0;
        }
        if (command == "first-section" || command == "visit-sections") {
            const auto problem = reader.visit_sections([&](const SectionInfo& entry, const DocumentReader* child) {
                std::cout << entry.id << ' ' << entry.profile << ' ';
                if (child) {
                    std::cout << static_cast<unsigned>(child->profile()) << '\n';
                } else {
                    std::cout << "opaque\n";
                }
                return command == "visit-sections";
            });
            return problem ? error(*problem) : 0;
        }
        const auto problem = reader.visit_blob_chunks([&](auto index, auto bytes) {
            std::cout << std::dec << index << ' ';
            hex(bytes);
            return command == "visit-chunks";
        });
        return problem ? error(*problem) : 0;
    }
    if (argc == 3 && (command == "visit-fields" || command == "visit-rows" ||
                      command == "first-field" || command == "first-row")) {
        const auto opened = DocumentReader::open_file(argv[2]);
        if (const auto* problem = std::get_if<DocumentError>(&opened)) {
            return error(*problem);
        }
        const auto& reader = std::get<DocumentReader>(opened);
        bool valid = true;
        if (command == "visit-fields" || command == "first-field") {
            const auto problem = reader.visit_fields([&](auto id, const FieldValue& item) {
                valid = item.type == ValueType::bytes;
                std::cout << std::dec << id << ' ' << item.bytes.size() << '\n';
                hex(item.bytes);
                return valid && command == "visit-fields";
            });
            return problem ? error(*problem) : (valid ? 0 : 2);
        }
        const auto problem = reader.visit_records([&](auto index, auto row) {
            std::cout << index;
            for (const auto& field : row) {
                valid = valid && field.storage == RecordStorage::payload;
                std::cout << ' ' << field.offset << '+' << field.length;
            }
            std::cout << '\n';
            return valid && command == "visit-rows";
        });
        return problem ? error(*problem) : (valid ? 0 : 2);
    }
    if (argc == 3 && command == "indexed-record") {
        const auto opened = DocumentReader::open_file(argv[2], {.list_checkpoint_interval = 1});
        if (const auto* problem = std::get_if<DocumentError>(&opened)) {
            return error(*problem);
        }
        const auto& reader = std::get<DocumentReader>(opened);
        if (reader.info().entry_count != 2 || reader.record_scan_bound() != 1) {
            return 2;
        }
        for (auto index : {2u, 1u, 0u}) {
            const auto boundary = reader.record_boundary(index);
            if (const auto* problem = std::get_if<DocumentError>(&boundary)) {
                return error(*problem);
            }
            std::cout << std::get<std::uint64_t>(boundary) << '\n';
        }
        const auto result = reader.record_field(0, 2);
        if (const auto* problem = std::get_if<DocumentError>(&result)) {
            return error(*problem);
        }
        const auto& value = std::get<std::optional<FieldValue>>(result);
        if (!value || value->type != ValueType::string) {
            return 2;
        }
        hex(value->bytes);
        return 0;
    }
    if (argc == 3 && command == "indexed-reverse") {
        const auto data = read_example(argv[2]);
        auto opened = DocumentReader::open_memory(data, {.list_checkpoint_interval = 1});
        if (const auto* problem = std::get_if<DocumentError>(&opened)) {
            return error(*problem);
        }
        const auto& reader = std::get<DocumentReader>(opened);
        for (auto i = reader.info().entry_count; i > 0; --i) {
            const auto found = reader.at(i - 1);
            if (const auto* problem = std::get_if<DocumentError>(&found)) {
                return error(*problem);
            }
            const auto& item = std::get<std::optional<FieldValue>>(found);
            if (!item) {
                return 2;
            }
            std::cout << std::dec << i - 1 << ' ' << static_cast<unsigned>(item->type) << ' ';
            hex(item->bytes);
        }
        return 0;
    }
    if (argc == 3 && command == "visit-strings") {
        const auto data = read_example(argv[2]);
        auto opened = DocumentReader::open_memory(data);
        if (const auto* problem = std::get_if<DocumentError>(&opened)) {
            return error(*problem);
        }
        bool valid = true;
        const auto problem = std::get<DocumentReader>(opened).visit_list(
            [&](std::uint64_t ordinal, const FieldValue& item) {
                valid = item.type == ValueType::string;
                if (valid) {
                    std::cout << std::dec << ordinal << ' ';
                    hex(item.bytes);
                }
                return valid;
            });
        return problem ? error(*problem) : (valid ? 0 : 2);
    }
    if (argc == 3 && command == "list-registered") {
        const std::array defs{FieldDefinition{5, "s", ValueType::string},
                              FieldDefinition{9, "n", ValueType::unsigned_integer}};
        constexpr std::array record{B{2}, B{9}, B{2}, B{0}, B{1}, B{5}, B{1}, B{0x41}};
        const std::array values{RecordValueInput{ValueType::record, record}};
        return write_example(argv[2], encode_registered_sequence(Profile::standard,
            SequenceLayout::heterogeneous, ValueType::record, values, defs, {1, 1, 1, 1, 1}));
    }
    if (argc == 3 && command == "list-nullable") {
        constexpr std::array accent{B{0xc3}, B{0xa9}};
        constexpr std::array xy{B{0x58}, B{0x59}};
        const std::array values{RecordValueInput{ValueType::string, {}},
            RecordValueInput{ValueType::null, {}}, RecordValueInput{ValueType::string, accent},
            RecordValueInput{ValueType::string, xy}};
        return write_example(argv[2], encode_sequence(Profile::standard,
            SequenceLayout::offsets, ValueType::string, values, {1, 1, 1, 1, 1}));
    }
    if (argc == 4 && (command == "schema-row" || command == "schema-empty" ||
                      command == "schema-duplicate")) {
        return write_schema_boundary(command, argv[2], argv[3]);
    }
    if (argc == 4 && (command == "grow-schema-string-1" || command == "grow-schema-short")) {
        constexpr std::string_view value = "LONG!";
        const auto data = read_example(argv[2]);
        return write_example(argv[3], replace_schema_field(data, 0, 1,
            RecordValueInput{ValueType::string, std::as_bytes(std::span{value})},
            command == "grow-schema-short" ? 67 : 68));
    }
    if (argc == 4 && (command == "replace-schema-string-8" || command == "replace-schema-string-1" ||
                      command == "set-schema-uint-7")) {
        const auto data = read_example(argv[2]);
        if (command == "set-schema-uint-7") {
            constexpr std::array value{B{43}};
            return write_example(argv[3], replace_schema_field(data, 0, 7,
                RecordValueInput{ValueType::unsigned_integer, value}));
        }
        constexpr std::array value{B{0x58}, B{0x59}};
        return write_example(argv[3], replace_schema_field(data, 0, command == "replace-schema-string-8" ? 8 : 1,
            RecordValueInput{ValueType::string, value}));
    }
    if (argc == 4 && (command == "append-schema-copy" || command == "erase-first-schema-row")) {
        const auto data = read_example(argv[2]);
        if (command == "erase-first-schema-row") {
            return write_example(argv[3], splice_schema_records(data, 0, 1));
        }
        const auto opened = DocumentReader::open_memory(data);
        if (const auto* problem = std::get_if<DocumentError>(&opened)) {
            return error(*problem);
        }
        const auto count = std::get<DocumentReader>(opened).info().entry_count;
        return write_example(argv[3], splice_schema_records(data, count, 0, data));
    }
    if ((argc == 3 && command == "custom-canonical") ||
        (argc == 4 && command == "compare-custom-canonical")) {
        const auto first = custom_canonical(argv[2]);
        if (const auto* problem = std::get_if<DocumentError>(&first)) {
            return error(*problem);
        }
        if (argc == 3) {
            hex(std::get<std::vector<B>>(first));
        } else {
            const auto second = custom_canonical(argv[3]);
            if (const auto* problem = std::get_if<DocumentError>(&second)) {
                return error(*problem);
            }
            std::cout << (std::get<std::vector<B>>(first) == std::get<std::vector<B>>(second) ? "equal\n" : "different\n");
        }
        return 0;
    }
    if (argc == 3) {
        if (command == "write-bytes-fields" || command == "write-bytes-short" ||
            command == "write-bytes-limit") {
            std::string data{"\x00\xff" "abc", 5};
            if (command == "write-bytes-short") {
                data.pop_back();
            }
            std::istringstream input(data);
            std::ostringstream output;
            const std::array fields{StreamedBytesField{1, "data", input, 5},
                                    StreamedBytesField{2, "empty", input, 0}};
            const auto problem = write_standard_bytes_fields(fields, output, command == "write-bytes-limit" ? 41 : 42);
            if (problem) {
                return command == "write-bytes-limit" && !output.str().empty() ? 2 : error(*problem);
            }
            std::ofstream file(argv[2], std::ios::binary);
            file << output.str();
            file.close();
            return file ? 0 : 2;
        }
        if (command == "write-raw-blob" || command == "write-short-blob") {
            constexpr std::string_view digits = "123456789";
            const auto chunk = BlobChunkInput{std::as_bytes(std::span{digits})};
            return write_example(argv[2], encode_blob(std::array{chunk, chunk},
                                                       command == "write-raw-blob" ? 51 : 50));
        }
        if (command == "stream-raw-blob") {
            std::istringstream input("123456789123456789");
            std::ofstream output(argv[2], std::ios::binary);
            if (const auto problem = write_blob_stream(input, output, 18, 9)) {
                return error(*problem);
            }
            output.close();
            return output ? 0 : 2;
        }
        if (command == "write-authenticated-stream") {
            std::istringstream input("proof!");
            std::ofstream output(argv[2], std::ios::binary);
            if (!output) {
                return 2;
            }
            BlobIdentity identity{};
            for (std::size_t i = 0; i < identity.size(); ++i) {
                identity[i] = static_cast<B>(i);
            }
            if (const auto problem = write_authenticated_blob_stream(input, output, 6, 3, identity, 9, Aes256Key{})) {
                output.close();
                std::filesystem::remove(argv[2]);
                return error(*problem);
            }
            output.close();
            return output ? 0 : 2;
        }
        if (command == "write-standard") {
            return write_example(argv[2], standard_example());
        }
        if (command == "write-packed") {
            return write_example(argv[2], packed_example());
        }
        if (command == "write-schema") {
            return write_example(argv[2], schema_example());
        }
    }
    if (argc == 3 && command == "open-schema-catalog") {
        return catalog_example(argv[2], {}, false);
    }
    if (argc == 4 && command == "write-schema-catalog") {
        return catalog_example(argv[2], argv[3], true);
    }
    if (argc == 4 && command == "replace-root-uint") {
        constexpr std::array replacement{B{0}, B{1}};
        const std::array changes{FieldMutation{1, std::span<const B>{replacement}}};
        return write_example(argv[3], mutate_standard_fields(read_example(argv[2]), changes));
    }
    if (argc == 4 && command == "replace-nested-uint") {
        std::array<B, 41> original{};
        std::ifstream input(argv[2], std::ios::binary);
        if (!input.read(reinterpret_cast<char*>(original.data()), static_cast<std::streamsize>(original.size())) ||
            input.peek() != std::char_traits<char>::eof()) {
            return 2;
        }
        constexpr std::array<std::uint64_t, 2> path{1, 2};
        constexpr std::array replacement{B{0}, B{1}};
        return write_example(argv[3], replace_standard_record_field(original, path, replacement));
    }
    if (argc == 4 && (command == "stream-replace" || command == "stream-replace-short")) {
        const auto child = encode_standard_fields_v1_1({});
        if (const auto* problem = std::get_if<DocumentError>(&child)) {
            return error(*problem);
        }
        const auto& bytes = std::get<std::vector<B>>(child);
        std::istringstream input(std::string(reinterpret_cast<const char*>(bytes.data()), bytes.size()));
        const auto length = bytes.size() + (command == "stream-replace-short" ? 1U : 0U);
        if (const auto problem = replace_streamed_section(argv[2], argv[3], 1, input, length)) {
            return error(*problem);
        }
        return 0;
    }
    if (argc == 4 && command == "stream-container") {
        // Only the stored extents from complete-layouts block 8 are inputs.
        std::ifstream input(argv[2], std::ios::binary);
        input.ignore(33);
        const std::array sections{StreamedSection{1, 1, true, input, 25},
                                  StreamedSection{2, 3, true, input, 25},
                                  StreamedSection{3, 0xff, false, input, 1}};
        if (const auto problem = publish_streamed_container(argv[3], sections, 84)) {
            return error(*problem);
        }
        return 0;
    }
    if (argc == 4 && command == "write-container") {
        return write_example(argv[3], container_example(argv[2]));
    }
    if (argc == 4 && (command == "migrate-nullable-schema" || command == "preview-nullable-schema" ||
                      command == "preview-dropped-id")) {
        return migrate_nullable_schema(command, argv[2], argv[3]);
    }
    if (argc == 4 && command == "reuse-blocks") {
        return reuse_blocks(argv[2], argv[3]);
    }
    if (argc == 4 && (command == "write-block-manifest" || command == "write-streamed-block-manifest")) {
        return write_block_manifest(argv[2], argv[3], command == "write-streamed-block-manifest");
    }
    const auto id = argc >= 4 ? number(argv[3]) : std::optional<std::uint64_t>{};
    if (argc == 4 && (command == "mapped-grow" || command == "mapped-invalid" || command == "mapped-overflow")) {
        return mapped_edit(command, argv[2], argv[3]);
    }
    if (command == "mapped-validate" && argc == 3) {
        const auto opened = DocumentReader::open_mapped(argv[2]);
        if (const auto* problem = std::get_if<DocumentError>(&opened)) {
            return error(*problem);
        }
        const auto problem = std::get<DocumentReader>(opened).validate_all();
        return problem ? error(*problem) : 0;
    }
    if (command == "mapped-field" && id && argc == 4) {
        return mapped_field(argv[2], *id);
    }
    if (argc == 4 && id && command == "forward-bytes-field") {
        std::ifstream input(argv[2], std::ios::binary);
        std::ostringstream output;
        const auto copied = DocumentReader::read_streamed_bytes_field(
            input, std::filesystem::file_size(argv[2]), *id, output, {.max_value_bytes = 2});
        if (const auto* problem = std::get_if<DocumentError>(&copied)) {
            return error(*problem);
        }
        if (!std::get<bool>(copied)) {
            return 3;
        }
        const auto bytes = output.str();
        hex(std::as_bytes(std::span{bytes}));
        return 0;
    }
    ReadLimits limits;
    limits.index_fields = command == "indexed-field";
    if (command == "read-bytes-field") {
        limits.max_value_bytes = 2;
    }
    CancellationToken cancel;
    if (command == "lazy-cancel-source") {
        limits.context = OperationContext::create({}, cancel);
    }
    if (command == "blob-eight-byte-limit") {
        limits.max_decompressed_chunk_bytes = 8;
    } else if (command == "blob-ratio-one") {
        limits.max_decompression_ratio = 1;
    }
    if (command == "stream-section") {
        limits.max_value_bytes = 3;
    }
    if (command == "fixture-auth") {
        // The published golden vector uses a zero test key and key ID 9.
        limits.section_key = [](std::uint64_t key) -> std::optional<Aes256Key> {
            return key == 9 ? std::optional{Aes256Key{}} : std::nullopt;
        };
    }
    bool allow_blob = true;
    if (command == "lazy-blob-recheck" || command == "lazy-chunk-recheck") {
        limits.blob_key = [&](std::uint64_t id) -> std::optional<Aes256Key> {
            return allow_blob && id == 9 ? std::optional{Aes256Key{}} : std::nullopt;
        };
    }
    if (command == "blob-fixture") {
        limits.blob_key = [](std::uint64_t id) -> std::optional<Aes256Key> {
            return id == 9 ? std::optional{Aes256Key{}} : std::nullopt;
        };
    }
    const auto opened = DocumentReader::open_file(argv[2], limits);
    if (const auto* problem = std::get_if<DocumentError>(&opened)) {
        return error(*problem);
    }
    const auto& reader = std::get<DocumentReader>(opened);
    if ((command == "blob-fixture" || command == "blob-eight-byte-limit" || command == "blob-ratio-one") &&
        argc == 3) {
        const auto range = reader.blob_range(0, 5);
        if (const auto* problem = std::get_if<DocumentError>(&range)) {
            return error(*problem);
        }
        hex(std::get<std::vector<B>>(range));
        return 0;
    }
    if (command == "lazy-validate" && argc == 3) {
        const LazyReader lazy(reader);
        const auto problem = lazy.reader().validate_all();
        return problem ? error(*problem) : 0;
    }
    if (argc == 4 && id && command == "read-bytes-field") {
        std::ostringstream output;
        const auto copied = reader.stream_bytes_field(*id, output);
        if (const auto* problem = std::get_if<DocumentError>(&copied)) {
            return error(*problem);
        }
        if (!std::get<bool>(copied)) {
            return 3;
        }
        const auto bytes = output.str();
        hex(std::as_bytes(std::span{bytes}));
        return 0;
    }
    if (argc == 4 && id && command == "indexed-field") {
        const auto selected = reader.field_view(*id);
        if (const auto* problem = std::get_if<DocumentError>(&selected)) {
            return error(*problem);
        }
        const auto& field = std::get<std::optional<FieldValueView>>(selected);
        if (!field) {
            return 3;
        }
        hex(field->payload.bytes());
        return 0;
    }
    if (argc == 3 && command == "lazy-chunk-recheck") {
        const LazyReader lazy(reader);
        const auto first = lazy.at(0);
        if (const auto* problem = std::get_if<DocumentError>(&first)) {
            return problem->code == DocumentErrorCode::provider_unavailable ? error(*problem) : 2;
        }
        const auto& item = std::get<std::optional<FieldValue>>(first);
        if (!item || item->type != ValueType::bytes) {
            return 2;
        }
        hex(item->bytes);
        allow_blob = false;
        const auto second = lazy.at(0);
        const auto* problem = std::get_if<DocumentError>(&second);
        return problem && lazy.stats().entries == 0 ? error(*problem) : 2;
    }
    if (argc == 3 && command == "lazy-blob-recheck") {
        const LazyReader lazy(reader);
        const auto first = lazy.blob_range(0, 5);
        if (const auto* problem = std::get_if<DocumentError>(&first)) {
            return problem->code == DocumentErrorCode::provider_unavailable ? error(*problem) : 2;
        }
        allow_blob = false;
        const auto second = lazy.blob_range(0, 5);
        const auto* problem = std::get_if<DocumentError>(&second);
        return problem && lazy.stats().entries == 0 ? error(*problem) : 2;
    }
    if (argc == 3 && command == "lazy-hit-limit") {
        const auto context = OperationContext::create({.max_materialized_bytes = 2});
        const LazyReader lazy(reader, {LazyCachePolicy::clock, 4096, false, context});
        const auto first = lazy.field(1);
        if (!std::holds_alternative<std::optional<FieldValue>>(first) || lazy.stats().entries != 1) {
            return 2;
        }
        const auto second = lazy.field(1);
        const auto* problem = std::get_if<DocumentError>(&second);
        return problem && lazy.stats().hits == 0 ? error(*problem) : 2;
    }
    if (argc == 3 && command == "lazy-cancel-source") {
        const LazyReader lazy(reader, {LazyCachePolicy::lru, 4096, false, OperationContext::create()});
        const auto first = lazy.field(1);
        if (!std::holds_alternative<std::optional<FieldValue>>(first) || lazy.stats().entries != 1) {
            return 2;
        }
        cancel.cancel();
        const auto second = lazy.field(1);
        const auto* problem = std::get_if<DocumentError>(&second);
        return problem && lazy.stats().hits == 0 ? error(*problem) : 2;
    }
    if (argc == 3 && (command == "lazy-field" || command == "lazy-uncached" || command == "lazy-clear")) {
        return lazy_field(reader, command == "lazy-uncached" ? 0 : 4096, command == "lazy-clear");
    }
    if (command == "lazy-list" && argc == 3) {
        return lazy_list(reader);
    }
    if (command == "fixture-auth" && argc == 3) {
        if (const auto problem = reader.validate_all()) {
            return error(*problem);
        }
        std::cout << "authenticated\n";
        return 0;
    }
    if (command == "feature" && id && argc == 4) {
        for (const auto& feature : reader.features()) {
            if (feature.id == *id) {
                std::cout << (feature.required ? "required " : "optional ");
                hex(feature.payload);
                return 0;
            }
        }
        return 3;
    }
    if (command == "stream-section" && id && argc == 4) {
        std::ostringstream sink;
        const auto copied = reader.stream_section_bytes(*id, sink);
        if (const auto* problem = std::get_if<DocumentError>(&copied)) {
            return error(*problem);
        }
        if (!std::get<bool>(copied)) {
            return 3;
        }
        const auto bytes = sink.str();
        hex(std::as_bytes(std::span{bytes}));
        return 0;
    }
    if (command == "section-bytes" && id && argc == 4) {
        const auto selected = reader.section_bytes(*id);
        if (const auto* problem = std::get_if<DocumentError>(&selected)) {
            return error(*problem);
        }
        if (const auto& value = std::get<std::optional<ByteView>>(selected)) {
            hex(value->bytes());
            return 0;
        }
        return 3;
    }
    if (command == "canonical-field" && id && argc == 4) {
        const auto selected = reader.field(*id);
        if (const auto* problem = std::get_if<DocumentError>(&selected)) {
            return error(*problem);
        }
        const auto& value = std::get<std::optional<FieldValue>>(selected);
        if (!value) {
            return 3;
        }
        const auto canonical = reader.canonical_bytes(*value);
        if (const auto* problem = std::get_if<DocumentError>(&canonical)) {
            return error(*problem);
        }
        hex(std::get<std::vector<B>>(canonical));
        return 0;
    }
    return 2;
}
