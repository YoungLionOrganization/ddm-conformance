# SPDX-License-Identifier: LGPL-3.0-only
"""DDM-02-C candidate oracle, separate from the release corpus."""
import argparse
import json
import platform
import re
import subprocess
import tempfile
from pathlib import Path

from lazy_cases import vector

EXPECTED = {
    "M-retain": "aabb", "M-fallback": "aabb", "M-failure": "aabb",
    "M-empty": "", "M-cross": "1122", "M-large": "33",
    "M-range": "truncated_input", "M-budget": "resource_limit",
    "M-cancel": "cancelled", "M-short": "io_error",
    "M-types": "-1/18446744073709551616/123e-2/80000000",
    "M-create": "destination_exists", "M-abort": "aabb", "M-retry": "ccbb",
    "M-conditional": "conflict", "M-race": "one-winner",
    "M-old": "aabb", "M-new": "ccbb", "M-explicit": "ccbb",
}
if platform.system() == "Windows":
    EXPECTED.update({"M-conditional": "unsupported_feature", "M-race": "unsupported_feature"})


def run(adapter, core, corpus, output):
    if not all(re.fullmatch("[0-9a-f]{40}(?:[0-9a-f]{24})?", revision) for revision in (core, corpus)):
        raise SystemExit("full core and conformance revisions required")
    source = vector("feature-envelopes")
    if len(source) != 27 or source[24:26] != bytes.fromhex("aabb"):
        raise SystemExit("feature fixture mismatch")
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        (root / "source").write_bytes(source)
        # Valid Standard bytes field with an eight-byte LEN and a sparse payload.
        header = bytes.fromhex("44444d00 01010100 0101080101 00 2300")
        header += (1).to_bytes(8, "little") + b"\x01\x06" + (1).to_bytes(8, "little") + b"x"
        with (root / "large").open("wb") as f:
            if platform.system() == "Windows":
                import msvcrt
                import ctypes
                from ctypes import wintypes
                count = wintypes.DWORD()
                if not ctypes.windll.kernel32.DeviceIoControl(
                    wintypes.HANDLE(msvcrt.get_osfhandle(f.fileno())), 0x900C4,
                    None, 0, None, 0, ctypes.byref(count), None
                ):
                    raise OSError("FSCTL_SET_SPARSE failed")
            f.write(header + (1).to_bytes(8, "little") + b"\x01" + ((1 << 32) + 18 - 52).to_bytes(8, "little"))
            f.seek(101)
            f.write(bytes.fromhex("ffffff 000000000000000001"))
            f.write((1).to_bytes(8, "little") + b"\x7b" + (1).to_bytes(8, "little") + b"\xfe")
            f.write(bytes.fromhex("00000080"))
            f.seek(65535)
            f.write(b"\x11\x22")
            f.seek((1 << 32) + 17)
            f.write(b"\x33")
        rows = {}
        for mode in ("mapped", "buffered"):
            data = subprocess.check_output([adapter, root, mode], text=True)
            actual = dict(line.split("=", 1) for line in data.splitlines())
            if len(data.splitlines()) != len(EXPECTED) or actual != EXPECTED:
                raise SystemExit(f"{mode} expected {EXPECTED} observed {actual}")
            rows[mode] = actual
            if (root / "source").read_bytes() != source or len(list(root.iterdir())) != 2:
                raise SystemExit("source change or staging leak")
        output.write_text(json.dumps(dict(version=1, core=core, corpus=corpus,
                                          source=source.hex(), observations=rows), indent=2) + "\n")
        print(platform.system(), rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("adapter")
    parser.add_argument("core")
    parser.add_argument("corpus")
    parser.add_argument("output", type=Path)
    run(**vars(parser.parse_args()))
