# SPDX-License-Identifier: LGPL-3.0-only
"""DDM-01-C candidate observations, independent of the core adapter."""
import re
import subprocess
import sys
import tempfile
from pathlib import Path

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures"


def vector(name, index=0):
    source = (FIXTURES / (name + ".md")).read_text()
    return bytes.fromhex(re.findall(r"```text\n([\s\S]*?)```", source)[index])


def container(*sections):
    # Bootstrap 1.0 with single-byte widths and contiguous required children.
    header = bytes.fromhex("44444d00 0100 1400 0101010101 00 1100 00")
    directory = bytearray([len(sections)])
    for i, child in enumerate(sections, 1):
        directory.extend([i, child[6], 1, len(header) + 1 + 5 * len(sections)
                          + sum(map(len, sections[:i-1])), len(child)])
    return header + directory + b"".join(sections)


def inputs():
    ref = bytes.fromhex("44444d00 0100 0100 0101010101 00 1500 0101150172 01010102")
    early = vector("standard-field")[:-1] + b"\xff"
    nested = bytearray(vector("nested-values"))
    nested[32] = 2
    return [early, nested, vector("nested-values", 1), vector("profile-records", 1),
            vector("blob-chunks"), container(ref, early), container(ref),
            container(ref, ref[:-1] + b"\x01"), container(ref, vector("profile-records"))]


# Last column is the exclusive source bound after open, or zero for no reads.
# Section 2 starts at 28 + 25. Its malformed final STRING starts at +57.
EXPECTED = """LA-early STRING:Ali 50
LA-later invalid_utf8@60
LA-full invalid_utf8@60
LA-list UINT:42 28
LA-overrun truncated_input@33
LA-record UINT:9 36
LA-row UINT:256 41
LA-end absent 0
LA-blob 89 35
LA-empty empty 0
LA-ref STRING:Ali 103
LA-missing invalid_structure
LA-cycle 2-hops
LA-budget resource_limit 0
LA-warm hit 0
LA-evict retained
LA-clear cold
LA-context conflict 0
LA-schema UINT:256
"""


def run(adapter):
    with tempfile.TemporaryDirectory() as directory:
        paths = []
        for number, data in enumerate(inputs()):
            file = Path(directory) / str(number)
            file.write_bytes(data)
            paths.append(file)
        result = subprocess.check_output([adapter, *paths], text=True)
        if result != EXPECTED:
            raise SystemExit(f"expected\n{EXPECTED}observed\n{result}")
        print(result, end="")


if __name__ == "__main__":
    run(sys.argv[1])
