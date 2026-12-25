// SPDX-License-Identifier: LGPL-3.0-only
#include <ddm/mapped_edit.hpp>
#include <ddm/numeric.hpp>
#include <algorithm>
#include <filesystem>
#include <fstream>
#include <future>
#include <iostream>
#include <stdexcept>

#ifdef DDM_WRAP_MAP
#include <sys/mman.h>
#include <cerrno>
static bool deny_map, attempted;
extern "C" void* __real_mmap(void*, size_t, int, int, int, off_t);
extern "C" void* __wrap_mmap(void* p, size_t n, int prot, int flags, int fd, off_t offset) {
    if (deny_map && fd >= 0) {
        attempted = true;
        errno = ENOMEM;
        return MAP_FAILED;
    }
    return __real_mmap(p, n, prot, flags, fd, offset);
}
#endif

using namespace ddm;
namespace fs = std::filesystem;
using Code = DocumentErrorCode;
using B = std::byte;

void check(bool ok, const char* id) {
    if (!ok) throw std::runtime_error(id);
}

std::string hex(const ByteView& view) {
    constexpr char digits[] = "0123456789abcdef";
    std::string result;
    for (auto b : view.bytes()) {
        auto v = std::to_integer<unsigned>(b);
        result += digits[v >> 4];
        result += digits[v & 15];
    }
    return result;
}

std::string number(const Integer& value) {
    std::string s;
    check(value.to_string(IntegerBase::decimal, s) == IntegerError::none, "format");
    return s;
}

ByteView slice(const DocumentReader& reader, std::uint64_t offset, std::size_t n) {
    return std::get<ByteView>(reader.byte_view(offset, n));
}

void typed(const DocumentReader& reader) {
    auto integer = std::get<Integer>(decode_integer_view({ValueType::integer, slice(reader, 101, 3)}));
    auto big = std::get<Integer>(decode_integer_view({ValueType::unsigned_integer, slice(reader, 104, 9)}));
    std::uint64_t small = 7;
    check(big.to_unsigned(small) == IntegerError::native_overflow && small == 7, "narrowing");
    auto decimal = std::get<Decimal>(decode_decimal_view(reader, {ValueType::decimal, slice(reader, 113, 18)}));
    auto fp = std::get<FloatValue>(decode_float_view({ValueType::floating, slice(reader, 131, 4)}));
    check(std::holds_alternative<DocumentError>(
        decode_decimal_view(reader, {ValueType::decimal, slice(reader, 113, 17)})), "short decimal");
    std::cout << "M-types=" << number(integer) << '/' << number(big) << '/'
              << number(decimal.coefficient()) << 'e' << number(decimal.exponent()) << '/'
              << std::hex << fp.bits() << std::dec << '\n';
}

void transactions(const fs::path& root, const ReadLimits& limits) {
    auto path = root / "copy";
    auto read = [&] {
        auto r = std::get<DocumentReader>(DocumentReader::open_mapped(path, limits));
        check(!r.validate_all(), "published file");
        return slice(r, 24, 2);
    };
    auto edit = [&](unsigned char value) {
        auto e = std::get<MappedEdit>(MappedEdit::open(root / "source", 28));
        e.bytes()[24] = B{value};
        return e;
    };
    auto initial = edit(0xaa);
    check(!initial.commit(path) && !initial.active(), "fresh commit");
    auto old = read();
    auto pending = edit(0xcc);
    check(pending.commit(path).value().code == Code::destination_exists, "create only");
    std::cout << "M-create=destination_exists\n";
    pending.abort();
    check(!pending.active() && pending.bytes().empty(), "abort");
    std::cout << "M-abort=" << hex(read()) << '\n';
    auto original = edit(0xcc);
    auto changed = std::move(original);
    check(!original.active() && !changed.resize(28), "move and resize");
    check(changed.commit(path, EditPolicy::explicit_replace).has_value() &&
          changed.active() && hex(read()) == "aabb", "rollback");
    check(!changed.resize(27) && !changed.commit(path, EditPolicy::explicit_replace), "retry");
    std::cout << "M-retry=" << hex(read()) << "\nM-explicit=" << hex(read())
              << "\nM-old=" << hex(old) << "\nM-new=" << hex(read()) << '\n';
    auto first = MappedEdit::open_conditional(path);
#ifdef _WIN32
    check(std::get<DocumentError>(first).code == Code::unsupported_feature, "unsupported CAS");
    check(edit(0xaa).commit(path, EditPolicy::replace_if_unchanged).value().code == Code::unsupported_feature,
          "no implicit replacement");
    std::cout << "M-conditional=unsupported_feature\nM-race=unsupported_feature\n";
#else
    const auto stamp = fs::last_write_time(path);
    {
        std::fstream out(path, std::ios::binary | std::ios::in | std::ios::out);
        out.seekp(24);
        out.put(static_cast<char>(0xaa));
        check(static_cast<bool>(out), "mutate");
    }
    fs::last_write_time(path, stamp);
    check(fs::last_write_time(path) == stamp &&
          std::get<MappedEdit>(first).commit(path, EditPolicy::replace_if_unchanged).value().code == Code::conflict &&
          hex(read()) == "aabb", "same timestamp conflict");
    std::cout << "M-conditional=conflict\n";
    auto left = std::get<MappedEdit>(MappedEdit::open_conditional(path));
    auto right = std::get<MappedEdit>(MappedEdit::open_conditional(path));
    auto compete = [&](MappedEdit& candidate, unsigned char value) {
        candidate.bytes()[24] = B{value};
        auto error = candidate.commit(path, EditPolicy::replace_if_unchanged);
        check(!error || error->code == Code::conflict, "writer result");
        return !error;
    };
    auto job = std::async(std::launch::async, [&] { return compete(left, 0xcc); });
    bool won = compete(right, 0xdd);
    check(won != job.get() && hex(read()) == (won ? "ddbb" : "ccbb"), "winner");
    std::cout << "M-race=one-winner\n";
#endif
    fs::remove(path);
}

int main(int argc, char** argv) {
    if (argc != 3) return 2;
    const fs::path root(argv[1]);
    const auto source = root / "source";
    const bool mapped = std::string(argv[2]) == "mapped";
    ReadLimits limits;
    limits.mapping_window_bytes = mapped ? 65536 : 0;
    auto metadata = [&](ReadLimits config) {
        auto reader = std::get<DocumentReader>(DocumentReader::open_mapped(source, config));
        check(reader.features().size() == 1 && reader.features()[0].id == 0x201, "feature identity");
        return slice(reader, 24, 2);
    };
    auto retained = metadata(limits);
    std::cout << "M-retain=" << hex(retained) << '\n';
    auto fallback = limits;
    fallback.mapping_window_bytes = 0;
    std::cout << "M-fallback=" << hex(metadata(fallback)) << '\n';
    auto denied = limits;
    OperationLimits cap;
    cap.max_retained_bytes = 2;
    denied.context = OperationContext::create(cap);
#ifdef DDM_WRAP_MAP
    deny_map = true;
    denied.context = OperationContext::create();
#endif
    std::cout << "M-failure=" << hex(metadata(denied)) << '\n';
#ifdef DDM_WRAP_MAP
    deny_map = false;
#ifndef DDM_DISABLE_MMAP
    check(!mapped || attempted, "missing mmap failure injection");
#endif
#endif
    cap.max_retained_bytes = 1;
    auto bounded = std::get<DocumentReader>(DocumentReader::open_file(source, {.context = OperationContext::create(cap)}));
    check(std::get<DocumentError>(bounded.byte_view(24, 2)).code == Code::resource_limit, "retention");
    std::cout << "M-budget=resource_limit\n";
    auto short_path = root / "short";
    fs::copy_file(source, short_path);
    fs::resize_file(short_path, 131072);
    {
        auto file = std::get<DocumentReader>(DocumentReader::open_file(short_path));
        fs::resize_file(short_path, 27);
        check(std::get<DocumentError>(file.byte_view(131071, 1)).code == Code::io_error, "short read");
        std::cout << "M-short=io_error\n";
    }
    fs::remove(short_path);
    transactions(root, limits);

    CancellationToken token;
    cap.max_retained_bytes = 131072;
    cap.max_live_allocated_bytes = 131072;
    limits.context = OperationContext::create(cap, token);
    std::size_t calls = 0, bytes = 0;
    limits.trace_read = [&](auto, auto length) { ++calls; bytes += length; };
    const std::uint64_t end = (1ULL << 32) + 18;
    {
        auto reader = std::get<DocumentReader>(DocumentReader::open_mapped(root / "large", limits));
        const bool active = reader.is_mapped();
#ifdef DDM_DISABLE_MMAP
        check(!active, "disabled mapping");
#else
        check(active == mapped, "mapping mode");
#endif
        typed(reader);
        auto old = slice(reader, 65535, 1);
        std::cout << "M-empty=" << hex(slice(reader, end, 0)) << '\n';
        check(std::get<DocumentError>(reader.byte_view(end, 1)).code == Code::truncated_input, "range");
        std::cout << "M-range=truncated_input\nM-cross=" << hex(slice(reader, 65535, 2)) << '\n';
        const auto before = calls;
        auto last = slice(reader, end - 1, 1);
        const auto cold = calls - before;
        const auto warm = calls;
        check(hex(slice(reader, end - 1, 1)) == hex(last) && hex(old) == "11", "turnover");
        std::cout << "M-large=" << hex(last) << '\n';
        token.cancel();
        check(std::get<DocumentError>(reader.byte_view(0, 1)).code == Code::cancelled, "cancel");
        std::cout << "M-cancel=cancelled\n";
        auto usage = limits.context->usage();
        std::cerr << "mapped=" << active << " size=" << end << " reads=" << calls
                  << " bytes=" << bytes << " cold=" << cold << " warm=" << calls - warm
                  << " peak=" << usage.peak_retained_bytes << '\n';
        check(bytes <= 256 && calls <= 32 && usage.peak_retained_bytes <= 131072 &&
              usage.peak_allocated_bytes <= 131072, "bounded source");
    }
    check(!limits.context->usage().retained_bytes, "window leak");
}
