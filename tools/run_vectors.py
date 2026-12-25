# SPDX-License-Identifier: LGPL-3.0-only

"""Run the independent Markdown vectors against a ddm-inspect executable."""

import argparse
from collections import Counter
import hashlib
import json
import os
from pathlib import Path
import platform
import queue
import re
import signal
import stat
import subprocess
import sys
import tempfile
import threading
import time

import lint_corpus


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "fixtures" / "cases.json"
DIAGNOSTIC = re.compile(r"([a-z][a-z0-9_]*) at byte [0-9]+(?: in field [0-9]+)?\n")


def digest(data):
    return hashlib.sha256(data).hexdigest()


def mutate(data, changes):
    return lint_corpus.apply_mutations(data, changes, "output")


def load_cases():
    manifest, checksum, cases, _ = lint_corpus.load_manifest(MANIFEST)
    return manifest, checksum, cases


def validator_digest():
    return digest(Path(lint_corpus.__file__).read_bytes())


def verify_authenticated_stream(data, expected):
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM

    offset = 0

    def take(count):
        nonlocal offset
        if count > len(data) - offset:
            raise ValueError(f"truncated writer output at byte {offset}")
        offset += count
        return data[offset - count:offset]

    def number(count):
        return int.from_bytes(take(count), "little")

    if take(10) != bytes.fromhex("44 44 4d 00 01 01 10 00 01 01"):
        raise ValueError("unexpected writer bootstrap")
    width = number(1)
    if not 1 <= width <= 8 or take(3) != bytes.fromhex("01 01 01"):
        raise ValueError("unexpected metadata widths or root")
    if number(2) != 16 + width or number(width) != 0 or number(1) != 13:
        raise ValueError("wrong header length, registry or mode")
    count = number(width)
    identity = take(16)
    key_id = number(8)
    if count != len(expected["chunk_sizes"]) or identity.hex() != expected["identity"] or key_id != 9:
        raise ValueError("wrong chunk count, blob identity or key ID")

    def crc32c(data):
        crc = 0xFFFFFFFF
        for byte in data:
            crc ^= byte
            for _ in range(8):
                crc = (crc >> 1) ^ (0x82F63B78 if crc & 1 else 0)
        return crc ^ 0xFFFFFFFF

    chunks = bytearray()
    nonces = set()
    for size in expected["chunk_sizes"]:
        codec = number(1)
        stored, logical, crc = number(width), number(width), number(4)
        if codec != 0 or stored != size or logical != size:
            raise ValueError("wrong raw chunk codec or extent")
        nonce, tag, ciphertext = take(12), take(16), take(stored)
        if nonce in nonces or crc32c(ciphertext) != crc:
            raise ValueError("duplicate nonce or ciphertext checksum mismatch")
        nonces.add(nonce)
        aad = b"DDB1" + identity + bytes([codec])
        aad += b"".join(value.to_bytes(8, "little") for value in (key_id, count, len(chunks), stored, logical))
        chunks.extend(AESGCM(bytes(32)).decrypt(nonce, ciphertext + tag, aad))

    if offset != len(data) or chunks.hex() != expected["plaintext"]:
        raise ValueError("unexpected trailing bytes or plaintext")


EXECUTION_TIMEOUT = 10
STREAM_LIMIT = 1024 * 1024


def run_bounded(command):
    """Drain both pipes concurrently, retaining at most one probe byte over each cap."""
    deadline = time.monotonic() + EXECUTION_TIMEOUT
    completed = queue.Queue()
    limit = STREAM_LIMIT

    def drain(name, pipe):
        try:
            with pipe:
                data = pipe.read(limit + 1)
            completed.put((name, data))
        except OSError as error:
            completed.put((name, error))

    grouped = os.name == "posix"
    process = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                               stderr=subprocess.PIPE, start_new_session=grouped)
    try:
        for name in ("stdout", "stderr"):
            reader = threading.Thread(target=drain, args=(name, getattr(process, name)), daemon=True)
            reader.start()
        streams = {}
        for _ in range(2):
            try:
                name, data = completed.get(timeout=max(0, deadline - time.monotonic()))
            except queue.Empty:
                raise subprocess.TimeoutExpired(command, EXECUTION_TIMEOUT) from None
            if isinstance(data, OSError):
                raise data
            if len(data) > limit:
                raise OSError(f"{name} exceeded {limit} bytes")
            streams[name] = data
        code = process.wait(timeout=max(0, deadline - time.monotonic()))
    except BaseException:
        # A child may still hold a pipe after the immediate command exited.
        try:
            if grouped:
                os.killpg(process.pid, signal.SIGKILL)
            else:
                process.kill()
        except ProcessLookupError:
            pass
        process.wait()
        raise

    def text(data):
        return data.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n")

    return subprocess.CompletedProcess(command, code, text(streams["stdout"]), text(streams["stderr"]))


def read_output(path, limit):
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode):
        raise ValueError("writer output is not a regular file")
    if info.st_size > limit:
        raise ValueError("writer output exceeds expected size")
    with path.open("rb") as stream:
        data = stream.read(limit + 1)
    if len(data) > limit:
        raise ValueError("writer output grew beyond expected size")
    return data


def authenticated_output_limit(expected):
    # At most eight bytes per width-dependent integer. The fixed header
    # includes mode, chunk count, identity and key ID. Each raw frame adds
    # codec, two extents, CRC, nonce and tag before the payload.
    sizes = expected["chunk_sizes"]
    return (16 + 8 + 1 + 8 + 16 + 8) + len(sizes) * (1 + 16 + 4 + 12 + 16) + sum(sizes)


def check(cli, files, assertion):
    wanted = None
    if "output_mutations" in assertion:
        source = files[assertion.get("output_from", "$input")].read_bytes()
        wanted = mutate(source, assertion["output_mutations"])
    command = [str(cli)]
    command.extend(str(files.get(arg, arg)) for arg in assertion["command"])
    try:
        result = run_bounded(command)
    except (OSError, UnicodeError, subprocess.TimeoutExpired) as error:
        return {"expected": assertion, "error": str(error), "status": "ERROR"}

    observed = {"exit": result.returncode, "stdout": result.stdout, "stderr": result.stderr}
    if result.returncode not in (0, 1, 2, 3):
        return {"expected": assertion, "observed": observed, "status": "ERROR"}
    expected = {"exit": assertion["exit"], "stdout": assertion.get("stdout", ""),
                "stderr": assertion.get("stderr", "")}
    comparison = dict(observed)
    if "error_code" in assertion:
        diagnostic = DIAGNOSTIC.fullmatch(result.stderr)
        comparison["stderr"] = diagnostic[1] if diagnostic else None
        expected["stderr"] = assertion["error_code"]
    passed = comparison == expected
    if assertion.get("output_absent"):
        try:
            files["$output"].lstat()
        except FileNotFoundError:
            observed["output_exists"] = False
        except OSError as error:
            return {"expected": assertion, "observed": observed, "error": str(error), "status": "ERROR"}
        else:
            observed["output_exists"] = True
        passed = passed and not observed["output_exists"]
    if wanted is not None:
        try:
            actual = read_output(files["$output"], len(wanted))
        except (OSError, ValueError) as error:
            observed["output_error"] = str(error)
            actual = None
        passed = passed and actual == wanted
        observed["output_sha256"] = digest(actual) if actual is not None else None
        observed["expected_output_sha256"] = digest(wanted)
        if actual is not None and actual != wanted:
            observed["first_different_byte"] = next(
                (index for index, (a, b) in enumerate(zip(actual, wanted)) if a != b),
                min(len(actual), len(wanted)),
            )
    if passed and "authenticated_stream" in assertion:
        try:
            from cryptography.exceptions import InvalidTag
        except ImportError as error:
            return {"expected": assertion, "observed": observed, "error": str(error), "status": "ERROR"}
        try:
            stream_spec = assertion["authenticated_stream"]
            data = read_output(files["$output"], authenticated_output_limit(stream_spec))
            verify_authenticated_stream(data, stream_spec)
        except (OSError, ValueError, InvalidTag) as error:
            observed["output_error"] = str(error) or "invalid authentication tag"
            passed = False
    return {"expected": assertion, "observed": observed, "status": "PASS" if passed else "FAIL"}


def input_digest(path, size):
    try:
        if path.is_symlink() or not path.is_file() or path.stat().st_size != size:
            return None
        with path.open("rb") as stream:
            return digest(stream.read(size + 1))
    except OSError:
        return None


def run_case(executables, directory, vector, case, data, inputs, providers):
    case_dir = directory / case["id"]
    case_dir.mkdir()
    files = {"$input": case_dir / "input.ddm", "$output": case_dir / "output.ddm"}
    files["$input"].write_bytes(data)
    for name, content in inputs.items():
        path = case_dir / f"{name}.ddm"
        path.write_bytes(content)
        files[f"${name}"] = path
    originals = {"$input": data, **{f"${name}": value for name, value in inputs.items()}}
    expected_inputs = {key: digest(value) for key, value in originals.items()}
    intact = True
    operations = []
    excluded = []
    for index, assertion in enumerate(case["assertions"]):
        when = assertion.get("when", {})
        if any(providers[name] != enabled for name, enabled in when.items()):
            excluded.append({"assertion_index": index, "when": when, "reason": "provider mismatch"})
            continue
        tool = assertion.get("tool", "cli")
        if executables[tool] is None:
            operation = {"expected": assertion, "status": "NOT_TESTED",
                         "reason": f"{tool} executable unavailable"}
        elif not intact:
            operation = {"expected": assertion, "status": "NOT_TESTED",
                         "reason": "a previous operation changed a fixture input"}
        else:
            operation = check(executables[tool], files, assertion)
            after = {key: input_digest(files[key], len(value)) for key, value in originals.items()}
            operation.setdefault("observed", {})["inputs_after_sha256"] = after
            intact = after == expected_inputs
            if not intact and operation["status"] != "ERROR":
                operation["status"] = "FAIL"
        operation["assertion_index"] = index
        operations.append(operation)
    statuses = {operation["status"] for operation in operations} or {"ERROR"}
    status = next(name for name in ("ERROR", "FAIL", "NOT_TESTED", "PASS") if name in statuses)
    return {"id": case["id"], "profile": case.get("profile", vector["profile"]), "version": vector["version"],
            "layout": vector["layout"], "source": vector["source"], "block": vector["block"],
            "authority": vector["authority"], "review": vector["review"],
            "input_sha256": digest(data),
            "auxiliary_sha256": {name: digest(content) for name, content in inputs.items()},
            "status": status, "operations": operations, "excluded_assertions": excluded}


def status_counts(records):
    counts = Counter(record["status"] for record in records)
    return {name: counts[name] for name in ("PASS", "FAIL", "ERROR", "NOT_TESTED")}


def coverage_rows(results):
    dimensions = ("profile", "version", "layout", "review")
    groups = {}
    for case in results:
        key = tuple(case.get(name) for name in dimensions)
        groups.setdefault(key, []).append(case)
    rows = []
    for key, group in groups.items():
        operations = (op for case in group for op in case.get("operations", []))
        rows.append({**dict(zip(dimensions, key)),
                     "cases": status_counts(group),
                     "operations": status_counts(operations),
                     "excluded_assertions": sum(len(case.get("excluded_assertions", [])) for case in group)})
    return rows


# Attribute evidence only to the command under test. Conversions, edits,
# analysis and snapshots are not direct coverage of a profile writer.
OPERATIONS = {
    "read": frozenset("""field nested-field element element-field record feature section-bytes
        stream-section visit-sections first-section visit-chunks first-chunk visit-map
        indexed-reverse indexed-record visit-fields first-field visit-rows first-row visit-strings indexed-field read-bytes-field forward-bytes-field
        lazy-list lazy-field lazy-uncached lazy-clear lazy-cancel-source lazy-hit-limit lazy-blob-recheck lazy-chunk-recheck
        mapped-field blob-range blob-fixture blob-eight-byte-limit blob-ratio-one
        open-schema-catalog read-block-manifest read-three-blocks read-delta""".split()),
    "write": frozenset("""write-standard write-raw-blob write-short-blob stream-raw-blob mapped-grow mapped-invalid mapped-overflow delta-create write-delta write-packed write-schema write-container write-schema-catalog
        write-block-manifest write-streamed-block-manifest write-authenticated-stream stream-container
        write-bytes-fields write-bytes-short write-bytes-limit
        list-one list-empty list-invalid list-nullable list-registered schema-row schema-empty
        schema-duplicate uint-choice uint-short""".split()),
    "validate": frozenset("validate lazy-validate mapped-validate reuse-blocks verify-block-manifest fixture-auth less-6-4 require-4".split()),
    "other": frozenset(),
}


def operation_matrix(results):
    dimensions = ("profile", "version", "layout", "review")
    groups = {}
    for case in results:
        key = tuple(case.get(name) for name in dimensions)
        group = groups.setdefault(key, {name: [] for name in OPERATIONS})
        for op in case.get("operations", []):
            command = op["expected"]["command"][0]
            role = next((role for role, commands in OPERATIONS.items() if command in commands), "other")
            group[role].append(op)
    rows = []
    for key, group in groups.items():
        cells = {}
        for role, operations in group.items():
            counts = status_counts(operations)
            status = next((s for s in ("ERROR", "FAIL", "NOT_TESTED", "PASS") if counts[s]), "NOT_TESTED")
            cells[role] = {"status": status, "counts": counts,
                           "expected_nonzero": sum(op["expected"]["exit"] != 0 for op in operations)}
        rows.append({**dict(zip(dimensions, key)), "cells": cells})
    return rows


def render_matrix(rows, providers):
    def text(value):
        return str(value or "unassigned").replace("|", "&#124;").replace("\n", " ")

    def label(cell):
        total = sum(cell["counts"].values())
        if not total:
            return "NOT_TESTED"
        return f'{cell["status"]} {total} ({cell["expected_nonzero"]})'

    enabled = ", ".join(sorted(name for name, flag in providers.items() if flag)) or "none"
    lines = ["## Candidate operation coverage", "", f"Enabled providers: {enabled}", "",
             "Cells show status, selected checks and (expected nonzero exits). "
             "NOT_TESTED without counts means no selected check. See JSON for exclusions and individual results.",
             "", "| Profile | Version | Layout | Review | Read | Write | Validate | Other |",
             "| --- | --- | --- | --- | --- | --- | --- | --- |"]
    for row in rows:
        values = [text(row[name]) for name in ("profile", "version", "layout", "review")]
        values.extend(label(row["cells"][role]) for role in OPERATIONS)
        lines.append("| " + " | ".join(values) + " |")
    return "\n".join(lines) + "\n"


def unique_keys(pairs):
    values = dict(pairs)
    if len(values) != len(pairs):
        raise ValueError("duplicate JSON key")
    return values


def probe_providers(executable, expected):
    result = run_bounded([str(executable), "providers"])
    if result.returncode != 0:
        raise ValueError(f"providers exited with {result.returncode}")

    actual = json.loads(result.stdout, object_pairs_hook=unique_keys)
    if (not isinstance(actual, dict) or actual.keys() != expected.keys()
            or not all(isinstance(value, bool) for value in actual.values())):
        raise ValueError("expected one boolean for each provider")
    if actual != expected:
        raise ValueError(f"provider mismatch: expected {expected}, observed {actual}")
    return actual


def check_destinations(paths, inputs):
    protected = {path.resolve() for path in inputs if path is not None}
    for path in paths:
        if path is None:
            continue
        if path.is_symlink() or (path.exists() and not path.is_file()):
            raise ValueError(f"expected a regular output path: {path}")
        target = path.resolve()
        if not target.parent.is_dir() or target in protected:
            raise ValueError(f"missing output directory or conflicting path: {path}")
        if target.exists() and any(other.exists() and target.samefile(other) for other in protected):
            raise ValueError(f"output aliases another file: {path}")
        protected.add(target)


def write_result(path, content):
    with tempfile.TemporaryDirectory(dir=path.parent) as folder:
        staged = Path(folder) / "result"
        staged.write_bytes(content.encode("utf-8"))
        staged.replace(path)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cli", type=Path, required=True, help="path to ddm-inspect")
    parser.add_argument("--adapter", type=Path, help="path to the independently built C++ adapter")
    parser.add_argument("--report", type=Path, help="write the observed results as JSON")
    parser.add_argument("--matrix", type=Path, help="write Markdown operation coverage")
    parser.add_argument("--implementation-revision", help="implementation revision to record in the report")
    parser.add_argument("--verify-providers", action="store_true",
                        help="require the CLI and any supplied adapter to confirm the provider flags")
    parser.add_argument("--openssl", action="store_true", help="expect an OpenSSL-enabled build")
    parser.add_argument("--zstd", action="store_true", help="expect a Zstd-enabled build")
    parser.add_argument("--lz4", action="store_true", help="expect an LZ4-enabled build")
    parser.add_argument("--deflate", action="store_true", help="expect a zlib-enabled build")
    args = parser.parse_args()
    cli = args.cli.resolve()
    if not cli.is_file():
        parser.error(f"ddm-inspect executable not found at {cli}")
    adapter = args.adapter.resolve() if args.adapter is not None else None
    if adapter is not None and not adapter.is_file():
        parser.error(f"C++ conformance adapter not found at {adapter}")
    executables = {"cli": cli, "adapter": adapter}
    try:
        manifest, manifest_digest, cases = load_cases()
        sources = {MANIFEST, cli, adapter, Path(__file__), Path(lint_corpus.__file__)}
        for vector in manifest["vectors"]:
            sources.add(MANIFEST.parent / vector["source"])
            for case in vector["cases"]:
                sources.update(MANIFEST.parent / ref["source"] for ref in case.get("inputs", {}).values())
        check_destinations((args.report, args.matrix), sources)
        adapter_digest = digest(adapter.read_bytes()) if adapter is not None else None
        executable_digest = digest(cli.read_bytes())
    except (OSError, ValueError, KeyError, IndexError) as error:
        parser.error(f"could not load the conformance inputs: {error}")
    providers = {"openssl": args.openssl, "zstd": args.zstd, "lz4": args.lz4, "deflate": args.deflate}
    observed_providers = {}
    if args.verify_providers:
        for tool, executable in executables.items():
            if executable is not None:
                try:
                    observed_providers[tool] = probe_providers(executable, providers)
                except (OSError, ValueError, subprocess.TimeoutExpired) as error:
                    parser.error(f"{tool} provider check failed: {error}")
    with tempfile.TemporaryDirectory(prefix="ddm-conformance-") as directory:
        results = [run_case(executables, Path(directory), vector, case, data, inputs, providers)
                   for vector, case, data, inputs in cases]
    results.extend({**case, "status": "NOT_TESTED"} for case in manifest["not_tested"])
    summary = status_counts(results)
    for result in results:
        print(f"{result['status']:10} {result['id']}")
        for operation in result.get("operations", []):
            if operation["status"] != "PASS":
                print(f"  {json.dumps(operation, ensure_ascii=False)}")
    print(" | ".join(f"{status}: {count}" for status, count in summary.items()))
    matrix = operation_matrix(results)
    if args.matrix is not None:
        write_result(args.matrix, render_matrix(matrix, providers))
    if args.report is not None:
        report = {"report_version": 1, "manifest_sha256": manifest_digest, "cli": str(cli),
                  "spec_revision": manifest["spec_revision"], "providers": providers,
                  "observed_providers": observed_providers,
                  "implementation_revision": args.implementation_revision,
                  "cli_sha256": executable_digest, "adapter_sha256": adapter_digest,
                  "platform": platform.platform(),
                  "execution_timeout_seconds": EXECUTION_TIMEOUT,
                  "stream_limit_bytes": STREAM_LIMIT,
                  "runner_sha256": digest(Path(__file__).read_bytes()),
                  "validator_sha256": validator_digest(),
                  "coverage": coverage_rows(results), "operation_matrix": matrix,
                  "invocation": sys.argv, "summary": summary, "cases": results}
        write_result(args.report, json.dumps(report, indent=2) + "\n")
    return 1 if summary["FAIL"] or summary["ERROR"] else 0


if __name__ == "__main__":
    sys.exit(main())
