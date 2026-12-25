# SPDX-License-Identifier: LGPL-3.0-only
"""Independent 1.1 BlobDDM oracle. DDM-03-C, 2026-12-25."""
from pathlib import Path
from lazy_cases import vector

BLOCK = 1 << 20
END = (1 << 32) + 37
SEED = 73


def crc32c(data):
    def entry(value):
        for _ in range(8):
            value = (value >> 1) ^ (0x82F63B78 if value & 1 else 0)
        return value
    table = [entry(i) for i in range(256)]
    crc = 0xffffffff
    for b in data:
        crc = (crc >> 8) ^ table[(crc ^ b) & 255]
    return (crc ^ 0xffffffff).to_bytes(4, "little")


def sentinel(position):
    if not 0 <= position < END:
        raise ValueError(position)
    index, within = divmod(position, BLOCK)
    if within in (0, 1, BLOCK-2, BLOCK-1) or position == END-1:
        return 1 + (SEED + 17 * within + 31 * (index % 7)) % 255
    return 0


def sparse(path):
    # Only write four bytes per MiB plus frame metadata and the tail.
    with path.open("wb") as out:
        out.write(bytes.fromhex("44444d00 01011000 0101040101 01 1400 00000000 0a"))
        out.write((4097).to_bytes(4, "little"))
        checks = {}
        for i in range(4097):
            pos = i * BLOCK
            n = min(BLOCK, END-pos)
            edges = bytes(sentinel(pos+k) for k in (0, 1, n-2, n-1))
            if (n, edges) not in checks:
                checks[n, edges] = crc32c(edges[:2] + bytes(n-4) + edges[2:])
            out.write(b"\0" + n.to_bytes(4, "little") * 2 + checks[n, edges] + edges[:2])
            out.seek(n-4, 1)
            out.write(edges[2:])
    if path.stat().st_blocks * 512 > 64 << 20:
        raise ValueError("sparse filesystem required")


def inputs(root):
    raw = bytearray(vector("blob-chunks"))
    raw[18] = 3
    raw += bytes([0, 3, 3]) + crc32c(b"xyz") + b"xyz"
    malformed = raw.copy()
    malformed[20] = 0
    (root / "malformed").write_bytes(malformed)
    damaged = raw.copy()
    damaged[42] ^= 1
    auth = vector("blob-authenticated")
    bad = bytearray(auth)
    bad[62] ^= 1
    for name, data in {"raw": raw, "bad": damaged, "short": raw[:-1],
                       "empty": raw[:18]+b"\0", "auth": auth, "tag": bad,
                       "zstd": vector("blob-chunks", 1), "lz4": vector("blob-codecs"),
                       "deflate": vector("blob-codecs", 1)}.items():
        (root / name).write_bytes(data)


def expected(providers):
    rows = {"B-cross": "89123456789xyz", "B-eof": "", "B-empty": "",
            "B-range": "invalid_structure@21", "B-overflow": "invalid_structure@1",
            "B-middle": "integrity_failure@42:123456789", "B-before": "123",
            "B-short": "truncated_input@58", "B-budget": "resource_limit@26",
            "B-cancel": "cancelled@0", "B-sink": "io_error@0",
            "B-forward": "123456789123456789xyz", "B-input": "truncated_input@3",
            "B-order": "123456789123456789xyz", "B-index": "1/0"}
    rows.update({"B-malformed": "invalid_structure@19", "B-full": "integrity_failure@42",
                 "B-during": "cancelled@0", "B-truncated": "truncated_input@60",
                 "B-cap": "resource_limit@26", "B-tail": "xyz"})
    for codec in ("zstd", "lz4", "deflate"):
        rows["B-"+codec] = "123456789" if codec in providers else "provider_unavailable@26"
    rows["B-auth"] = "proof" if "openssl" in providers else "provider_unavailable@78"
    rows["B-tag"] = "integrity_failure@78" if "openssl" in providers else "provider_unavailable@78"
    for name in ("auth", "tag", "zstd", "deflate", "lz4"):
        rows["B-pipe-"+name] = rows["B-"+name]
    return rows


def large_cases():
    return {"B-large-"+str(at): bytes(sentinel(at+k) for k in range(n)).hex()
            for at, n in [(BLOCK-2, 4), (2**32-2, 4), (END-2, 2), (END, 0)]}


def run():
    import argparse
    import json
    import platform
    import subprocess
    import tempfile
    parser = argparse.ArgumentParser()
    parser.add_argument("adapter")
    parser.add_argument("core")
    parser.add_argument("corpus")
    parser.add_argument("output", type=Path)
    for flag in ("large", "openssl", "zstd", "deflate", "lz4"):
        parser.add_argument("--"+flag, action="store_true")
    args = parser.parse_args()
    providers = [p for p in ("openssl", "zstd", "deflate", "lz4") if getattr(args, p)]
    oracle = expected(providers)
    report = dict(version=1, core=args.core, corpus=args.corpus, providers=providers,
                  platform=platform.system(), observations={})
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        inputs(root)
        if args.large:
            sparse(root / "large")
            oracle.update(large_cases())
            report.update(seed=SEED, logical=END, stored=(root / "large").stat().st_size)
        for workers in ("1", "4"):
            lines = subprocess.check_output([args.adapter, folder, workers], text=True,
                                            timeout=120).splitlines()
            actual = dict(line.split("=", 1) for line in lines)
            if actual != oracle or len(lines) != len(oracle):
                raise SystemExit(f"workers={workers} expected/observed " + str({
                    k: (oracle.get(k), actual.get(k)) for k in oracle.keys() | actual.keys()
                    if oracle.get(k) != actual.get(k)}))
            report["observations"][workers] = actual
            print(platform.system(), workers, len(actual), "passed", providers)
    args.output.write_text(json.dumps(report, indent=2)+"\n")


if __name__ == "__main__":
    run()
