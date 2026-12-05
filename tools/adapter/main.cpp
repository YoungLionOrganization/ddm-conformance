// SPDX-License-Identifier: GPL-3.0-only

#include "ddm/document.hpp"
#include "ddm/lazy.hpp"
#include "ddm/writer.hpp"

#include <array>
#include <charconv>
#include <fstream>
#include <iomanip>
#include <iostream>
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
        case DocumentErrorCode::provider_unavailable: name = "provider_unavailable"; break;
        case DocumentErrorCode::key_unavailable: name = "key_unavailable"; break;
        case DocumentErrorCode::integrity_failure: name = "integrity_failure"; break;
        default: break;
    }
    std::cerr << name << " at byte " << problem.offset << '\n';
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

int write_standard(const std::filesystem::path& output) {
    constexpr std::string_view name = "Ali";
    constexpr std::string_view scope = "read";
    constexpr std::array age{B{20}};
    const std::array fields{
        StandardField{1, "name", ValueType::string, std::as_bytes(std::span{name})},
        StandardField{2, "age", ValueType::unsigned_integer, age},
        StandardField{3, "scope", ValueType::string, std::as_bytes(std::span{scope})},
    };
    const auto encoded = encode_standard_fields_v1_1(fields, {}, {1, 1, 2, 1, 2});
    if (const auto* problem = std::get_if<DocumentError>(&encoded)) {
        return error(*problem);
    }
    const auto& bytes = std::get<std::vector<B>>(encoded);
    std::ofstream stream(output, std::ios::binary);
    stream.write(reinterpret_cast<const char*>(bytes.data()), static_cast<std::streamsize>(bytes.size()));
    stream.close();
    return stream ? 0 : 1;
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
        std::cout << (reader.is_mapped() ? "mapped " : "buffered ");
    }
    if (!view) {
        return 3;
    }
    hex(view->payload.bytes());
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
    if (argc == 3 && std::string_view(argv[1]) == "write-standard") {
        return write_standard(argv[2]);
    }
    if (argc < 3 || argc > 5) {
        return 2;
    }
    const std::string_view command = argv[1];
    const auto id = argc >= 4 ? number(argv[3]) : std::optional<std::uint64_t>{};
    if (command == "mapped-field" && id && argc == 4) {
        return mapped_field(argv[2], *id);
    }
    ReadLimits limits;
    if (command == "fixture-auth") {
        // The published golden vector uses a zero test key and key ID 9.
        limits.section_key = [](std::uint64_t key) -> std::optional<Aes256Key> {
            return key == 9 ? std::optional{Aes256Key{}} : std::nullopt;
        };
    }
    const auto opened = DocumentReader::open_file(argv[2], limits);
    if (const auto* problem = std::get_if<DocumentError>(&opened)) {
        return error(*problem);
    }
    const auto& reader = std::get<DocumentReader>(opened);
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
