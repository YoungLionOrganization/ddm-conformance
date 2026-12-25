// SPDX-License-Identifier: LGPL-3.0-only
#include <ddm/lazy.hpp>
#include <algorithm>
#include <array>
#include <iostream>
#include <stdexcept>

using namespace ddm;
using Error = DocumentErrorCode;
using View = std::optional<FieldValueView>;
using Child = std::optional<DocumentReader>;
using Value = std::optional<FieldValue>;

void require(bool ok, const char* message) {
    if (!ok) throw std::runtime_error(message);
}

struct Trace {
    std::uint64_t end{}, calls{}, bytes{};
    void read(std::uint64_t offset, std::size_t length) {
        end = std::max(end, offset + length);
        ++calls;
        bytes += length;
    }
};

std::string text(std::span<const std::byte> data) {
    return {reinterpret_cast<const char*>(data.data()), data.size()};
}

int main(int argc, char** argv) {
    if (argc != 10) return 2;
    Trace trace;
    ReadLimits limits;
    limits.trace_read = [&](auto offset, auto size) { trace.read(offset, size); };
    auto open = [&](int index, std::size_t cache = 65536, std::size_t hops = 16) {
        OperationLimits budget;
        budget.max_reference_steps = hops;
        limits.context = std::make_shared<OperationContext>(budget);
        auto source = DocumentReader::open_file(argv[index], limits);
        require(std::holds_alternative<DocumentReader>(source), argv[index]);
        trace = {};
        return LazyReader(std::get<DocumentReader>(source), {LazyCachePolicy::lru, cache});
    };
    auto number = [&](const char* id, DocumentResult<View> result) {
        auto view = std::get<View>(result).value();
        require(view.type == ValueType::unsigned_integer, id);
        std::cout << id << " UINT:" << view.payload.read_uint_le(0, view.payload.size()).value()
                  << ' ' << trace.end << '\n';
    };
    auto early = open(1);
    auto first = std::get<Value>(early.field(1)).value();
    require(first.type == ValueType::string, "early type");
    std::cout << "LA-early STRING:" << text(first.bytes) << ' ' << trace.end << '\n';
    auto later = std::get<DocumentError>(early.field(3));
    auto full = early.reader().validate_all().value();
    require(later.code == Error::invalid_utf8 && full.code == later.code, "later error");
    std::cout << "LA-later invalid_utf8@" << later.offset << "\nLA-full invalid_utf8@" << full.offset << '\n';

    auto list = open(2);
    auto before = limits.context->usage().materialized_bytes;
    number("LA-list", list.field_path_view(1, std::array<std::uint64_t, 1>{0}));
    require(limits.context->usage().materialized_bytes - before == 1, "list decoded bytes");
    auto over = std::get<DocumentError>(list.field_path_view(1, std::array<std::uint64_t, 2>{1, 0}));
    require(over.code == Error::truncated_input, "nested extent");
    std::cout << "LA-overrun truncated_input@" << over.offset << '\n';
    auto nested = open(3);
    number("LA-record", nested.field_path_view(1, std::array<std::uint64_t, 1>{2}));
    auto row = open(4);
    number("LA-row", row.record_field_view(1, 7));
    trace = {};
    require(!std::get<View>(row.record_field_view(2, 7)), "end");
    std::cout << "LA-end absent " << trace.calls << '\n';

    auto blob = open(5);
    auto slice = std::get<ByteView>(blob.blob_view(7, 2));
    std::cout << "LA-blob " << text(slice.bytes()) << ' ' << trace.end << '\n';
    trace = {};
    require(std::get<ByteView>(blob.blob_view(18, 0)).size() == 0, "empty");
    std::cout << "LA-empty empty " << trace.calls << '\n';

    auto root = open(6);
    auto origin = std::get<Child>(root.section(1)).value();
    auto ref = std::get<Value>(origin.field(1)).value();
    auto target = std::get<DocumentReader>(root.resolve_reference(origin, ref));
    auto selected = std::get<View>(target.field_view(1)).value();
    require(selected.type == ValueType::string, "reference type");
    std::cout << "LA-ref STRING:" << text(selected.payload.bytes()) << ' ' << trace.end << '\n';
    auto missing = open(7);
    auto alone = std::get<Child>(missing.section(1)).value();
    require(std::get<DocumentError>(alone.field(1)).code == Error::invalid_structure &&
            std::get<DocumentError>(missing.resolve_reference(alone, ref)).code == Error::invalid_structure,
            "missing target");
    std::cout << "LA-missing invalid_structure\n";

    auto cycle = open(8, 65536, 2);
    auto current = std::get<Child>(cycle.section(1)).value();
    for (int i = 0; i < 2; ++i) {
        auto link = std::get<Value>(current.field(1)).value();
        current = std::get<DocumentReader>(cycle.resolve_reference(current, link));
    }
    require(std::get<Value>(current.field(1))->bytes == ref.bytes, "cycle");
    std::cout << "LA-cycle " << limits.context->usage().reference_steps << "-hops\n";
    trace = {};
    require(std::get<DocumentError>(cycle.resolve_reference(current, ref)).code == Error::resource_limit,
            "reference budget");
    std::cout << "LA-budget resource_limit " << trace.calls << '\n';

    auto probe = open(6);
    static_cast<void>(std::get<Child>(probe.section(2)).value());
    const auto cap = probe.stats().bytes;
    auto cache = open(6, cap);
    auto retained = std::get<Child>(cache.section(2)).value();
    const auto cold = trace;
    auto usage = limits.context->usage();
    trace = {};
    for (int i = 0; i < 3; ++i) static_cast<void>(std::get<Child>(cache.section(2)).value());
    const auto warm = limits.context->usage();
    require(cold.calls && cache.stats().hits == 3 && usage.retained_bytes == cap &&
            warm.retained_bytes == cap && warm.peak_retained_bytes == usage.peak_retained_bytes,
            "metadata residency");
    std::cerr << "section cold/warm calls " << cold.calls << '/' << trace.calls
              << " bytes " << cold.bytes << '/' << trace.bytes
              << " retained " << usage.retained_bytes << '/' << warm.retained_bytes
              << " peak " << usage.peak_retained_bytes << '/' << warm.peak_retained_bytes << '\n';
    std::cout << "LA-warm hit " << trace.calls << '\n';
    auto held = std::get<View>(retained.field_view(1)).value();
    static_cast<void>(std::get<Child>(cache.section(1)).value());
    require(cache.stats().evictions && text(held.payload.bytes()) == "Ali" &&
            text(std::get<Value>(retained.field(1))->bytes) == "Ali", "retained view");
    std::cout << "LA-evict retained\n";
    cache.clear_cache();
    trace = {};
    static_cast<void>(std::get<Child>(cache.section(1)).value());
    require(trace.calls && cache.stats().misses == 3, "cold after clear");
    std::cout << "LA-clear cold\n";
    trace = {};
    require(std::get<DocumentError>(cache.resolve_reference(origin, ref)).code == Error::conflict, "scope");
    std::cout << "LA-context conflict " << trace.calls << '\n';
    auto schema = open(9);
    auto records = std::get<Child>(schema.section(2)).value();
    trace = {};
    auto again = std::get<Child>(schema.section(2)).value();
    require(records.schema_info() && again.schema_info() && !trace.calls, "schema reuse");
    auto field = std::get<Value>(again.resolved_record_field(0, 7)).value();
    require(field.type == ValueType::unsigned_integer &&
            field.bytes == std::vector<std::byte>{std::byte{0}, std::byte{1}, std::byte{0}}, "schema");
    std::cout << "LA-schema UINT:256\n";
}
