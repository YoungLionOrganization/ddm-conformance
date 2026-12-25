// SPDX-License-Identifier: LGPL-3.0-only
// DDM-03-C public API probe, 2026-12-25.
#include <ddm/lazy.hpp>
#include <atomic>
#include <fstream>
#include <future>
#include <iostream>
#include <sstream>

using namespace ddm;
using namespace std::string_literals;

std::string error(DocumentError e) {
    using C = DocumentErrorCode;
    std::string name;
    switch (e.code) {
#define CASE(x) case C::x: name = #x; break
        CASE(invalid_structure);
        CASE(resource_limit);
        CASE(integrity_failure);
        CASE(provider_unavailable);
        CASE(cancelled);
        CASE(io_error);
        CASE(truncated_input);
#undef CASE
        default: throw std::runtime_error("unexpected error code");
    }
    return name + "@" + std::to_string(e.offset);
}

void row(std::string id, std::string value) {
    std::cout << "B-" << id << "=" << value << "\n";
}

struct Pipe : std::streambuf {
    explicit Pipe(std::string& data) { setg(data.data(), data.data(), data.data()+data.size()); }
};
struct Short : std::streambuf {
    std::streamsize xsputn(const char*, std::streamsize n) override { return n-1; }
};

int main(int argc, char** argv) {
    if (argc != 3) return 2;
    const std::filesystem::path root(argv[1]);
    ReadLimits defaults;
    defaults.blob_workers = std::stoul(argv[2]);
    defaults.blob_key = [](auto id) -> std::optional<Aes256Key> {
        if (id == 9) return Aes256Key{};
        return std::nullopt;
    };
    auto open = [&](std::string name, ReadLimits limits) {
        return std::get<DocumentReader>(DocumentReader::open_file(root/name, limits));
    };
    auto stream = [](const auto& reader, std::uint64_t start, std::uint64_t length) {
        std::ostringstream out;
        auto e = reader.stream_blob_range(start, length, out);
        if (!e) return out.str();
        return error(*e) + (out.str().empty() ? "" : ":" + out.str());
    };
    auto pipe = [&](std::string name, std::uint64_t n, std::size_t cut = 0) {
        std::ifstream input(root/name, std::ios::binary);
        std::string data(std::istreambuf_iterator<char>{input}, {});
        auto size = data.size();
        data.resize(size-cut);
        Pipe source(data);
        std::istream in(&source);
        std::ostringstream out;
        auto e = DocumentReader::read_streamed_blob_range(in, size, 0, n, out, defaults);
        if (e && !cut && !out.str().empty()) throw std::runtime_error("unverified output");
        return e ? error(*e) : out.str();
    };
    auto raw = open("raw", defaults);
    row("cross", stream(raw, 7, 14));
    row("tail", stream(raw, 18, 3));
    row("eof", stream(raw, 21, 0));
    row("empty", stream(open("empty", defaults), 0, 0));
    row("range", stream(raw, 21, 1));
    row("overflow", stream(raw, 1, UINT64_MAX));
    auto bad = open("bad", defaults);
    row("before", stream(bad, 0, 3));
    row("middle", stream(bad, 0, 21));
    row("full", error(bad.validate_all().value()));
    for (auto name : {"short", "malformed"})
        row(name, error(std::get<DocumentError>(DocumentReader::open_file(root/name))));
    row("forward", pipe("raw", 21));
    row("truncated", pipe("raw", 21, 1));
    row("input", pipe("raw", 21, 58));
    Short short_sink;
    std::ostream sink(&short_sink);
    row("sink", error(raw.stream_blob_range(0, 21, sink).value()));
    auto small = defaults;
    small.max_value_bytes = 8;
    row("budget", stream(open("raw", small), 0, 1));
    small = defaults;
    small.max_decompressed_chunk_bytes = 8;
    row("cap", stream(open("zstd", small), 0, 1));
    for (std::string name : {"zstd", "lz4", "deflate", "auth", "tag"}) {
        auto n = name == "auth" || name == "tag" ? 5 : 9;
        row(name, stream(open(name, defaults), 0, n));
        row("pipe-"+name, pipe(name, n));
    }
    for (bool during : {false, true}) {
        auto limits = defaults;
        auto ctx = limits.context = OperationContext::create();
        if (during) limits.blob_verified = [&](auto i) { if (i == 0) ctx->cancel(); };
        auto r = open("raw", limits);
        const auto live = ctx->usage().live_allocated_bytes;
        if (!during) ctx->cancel();
        row(during ? "during" : "cancel", stream(r, 0, 21));
        if (ctx->usage().live_allocated_bytes != live) return 3;
    }
    auto ordered = defaults;
    std::promise<void> second;
    auto ready = second.get_future();
    if (ordered.blob_workers > 1) {
        ordered.trace_read = [&](auto at, auto) {
            if (at == 26 && ready.wait_for(std::chrono::seconds(5)) != std::future_status::ready)
                std::terminate();
        };
        ordered.blob_verified = [&](auto index) { if (index == 1) second.set_value(); };
    }
    row("order", stream(open("raw", ordered), 0, 21));
    std::atomic<unsigned> reads{};
    defaults.trace_read = [&](auto, auto) { ++reads; };
    LazyReader lazy(open("raw", defaults));
    reads = 0;
    auto a = lazy.blob_range(18, 2);
    auto first = reads.exchange(0);
    auto b = lazy.blob_range(18, 2);
    if (std::get<0>(a) != std::get<0>(b)) return 4;
    row("index", std::to_string(first)+"/"+std::to_string(reads.load()));
    if (std::filesystem::exists(root/"large")) {
        auto ctx = defaults.context = OperationContext::create({.max_live_allocated_bytes = 8 << 20});
        auto r = open("large", defaults);
        constexpr auto end = (1ULL << 32)+37;
        if (r.blob_size() != end) return 5;
        for (auto at : {(1ULL<<20)-2, (1ULL<<32)-2, end-2, end}) {
            auto s = stream(r, at, std::min(4ULL, end-at));
            std::string hex;
            for (unsigned char c : s) {
                hex += "0123456789abcdef"[c>>4];
                hex += "0123456789abcdef"[c&15];
            }
            row("large-"+std::to_string(at), hex);
        }
        if (ctx->usage().peak_allocated_bytes > (8 << 20)) return 6;
    }
}
