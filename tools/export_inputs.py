# SPDX-License-Identifier: LGPL-3.0-only
"""Build or verify a reproducible candidate input package from this checkout."""

import argparse
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo

import lint_corpus


def build(manifest_path=lint_corpus.DEFAULT_MANIFEST):
    manifest, checksum, cases, _ = lint_corpus.load_manifest(manifest_path)
    index = {
        "package_version": 1,
        "manifest_sha256": checksum,
        "spec_revision": manifest["spec_revision"],
        "not_tested": manifest["not_tested"],
        "cases": [],
    }
    members = {}
    for vector, case, data, inputs in cases:
        entry = {name: vector[name] for name in ("source", "block", "layout", "version", "review", "authority")}
        entry.update(id=case["id"], profile=case.get("profile", vector["profile"]), files={})
        for name, content in {"input": data, **inputs}.items():
            path = f"cases/id-{case['id']}/file-{name}.bin"
            members[path] = content
            entry["files"]["$" + name] = {
                "path": path,
                "size": len(content),
                "sha256": sha256(content).hexdigest(),
            }
        index["cases"].append(entry)
    members["index.json"] = (json.dumps(index, indent=2, sort_keys=True) + "\n").encode("utf-8")
    stream = BytesIO()
    with ZipFile(stream, "w") as archive:
        for path, data in sorted(members.items()):
            info = ZipInfo(path, (1980, 1, 1, 0, 0, 0))
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data)
    return stream.getvalue()


def publish(path, expected):
    # Only link a complete archive. Never replace a previous evidence file.
    with TemporaryDirectory(dir=path.parent) as folder:
        staged = Path(folder) / "inputs.zip"
        staged.write_bytes(expected)
        os.link(staged, path)


def verify(path, expected):
    # Compare the full canonical encoding, including the index, member list
    # and central directory, without extracting or decompressing user data.
    if not path.is_file() or path.stat().st_size != len(expected):
        raise ValueError("invalid package file or length")
    with path.open("rb") as stream:
        if stream.read(len(expected) + 1) != expected:
            raise ValueError("package differs from the validated checkout")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    parser.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    try:
        expected = build()
        if args.verify:
            verify(args.path, expected)
        else:
            publish(args.path, expected)
    except (ValueError, OSError) as error:
        parser.error(str(error))
    print(f"{sha256(expected).hexdigest()}  {args.path}")


if __name__ == "__main__":
    main()
