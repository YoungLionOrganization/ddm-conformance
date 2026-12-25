# SPDX-License-Identifier: LGPL-3.0-only

"""Validate conformance manifest, Markdown hex blocks, mutations and provider branches without core."""

import argparse
import hashlib
import itertools
import json
from pathlib import Path
import re
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_MANIFEST = ROOT / "fixtures" / "cases.json"
HEX_BLOCK = re.compile(r"^```text\s*\n(.*?)^```\s*$", re.MULTILINE | re.DOTALL)
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
CASE_ID_RE = re.compile(r"^[A-Z0-9][A-Z0-9_-]*$")
INPUT_NAME_RE = re.compile(r"^[a-z][a-z0-9_]*$")
PLACEHOLDER_RE = re.compile(r"^\$[a-z][a-z0-9_]*$")
PLACEHOLDER_MARKER_RE = re.compile(r"\b(?:TODO|TBD|FIXME|XXX|PLACEHOLDER)\b", re.IGNORECASE)

PROVIDERS = ("openssl", "zstd", "lz4", "deflate")
ALLOWED_TOOLS = {"cli", "adapter"}
PROFILES = {"StandardDDM", "SchemaDDM", "PackedDDM", "ContainerDDM", "BlobDDM",
            "LazyDDM", "MappedDDM", "DeltaDDM", "ImmutableDDM"}
ALLOWED_REVIEWS = {"candidate", "approved"}
ALLOWED_EXITS = {0, 1, 2, 3}
ERROR_CODES = {
    "io_error",
    "truncated_input",
    "invalid_magic",
    "invalid_width",
    "unsupported_feature",
    "invalid_structure",
    "invalid_utf8",
    "provider_unavailable",
    "key_unavailable",
    "durability_uncertain",
    "constraint_violation",
    "destination_exists",
    "integrity_failure",
    "resource_limit",
    "cancelled",
    "conflict",
}


class CorpusLintError(ValueError):
    """Raised when the conformance manifest or fixtures violate structural rules."""


def _sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _require(cond: bool, msg: str) -> None:
    if not cond:
        raise CorpusLintError(msg)


def _read_hex_source(fixtures_dir: Path, ref: dict, context: str) -> bytes:
    _require(isinstance(ref, dict), f"{context}: vector source reference must be an object")
    for field in ("source", "block", "sha256"):
        _require(field in ref, f"{context}: missing required key {field!r}")
    source_name = ref["source"]
    _require(isinstance(source_name, str) and bool(source_name), f"{context}: invalid source string")
    _require(not PLACEHOLDER_MARKER_RE.search(source_name), f"{context}: placeholder marker in source {source_name!r}")

    _require("/" not in source_name and "\\" not in source_name and "\0" not in source_name
             and ":" not in source_name, f"{context}: source path escapes fixtures dir or is not a file name")
    base_dir = fixtures_dir.resolve()
    source = fixtures_dir / source_name
    _require(not source.is_symlink(), f"{context}: symbolic fixture source {source_name!r}")
    target = source.resolve()
    _require(target.parent == base_dir and target.suffix == ".md",
             f"{context}: source path {source_name!r} escapes fixtures dir or lacks .md suffix")
    _require(target.is_file(), f"{context}: source file does not exist: {source_name}")

    block = ref["block"]
    _require(isinstance(block, int) and not isinstance(block, bool) and block >= 1,
             f"{context}: invalid 1-based block index {block!r}")
    sha = ref["sha256"]
    _require(isinstance(sha, str) and SHA256_RE.fullmatch(sha) is not None,
             f"{context}: invalid sha256 digest {sha!r}")

    text = target.read_text(encoding="utf-8")
    blocks = HEX_BLOCK.findall(text)
    _require(1 <= block <= len(blocks), f"{context}: no ```text block #{block} in {source_name}")
    try:
        raw = bytes.fromhex(blocks[block - 1])
    except ValueError as exc:
        raise CorpusLintError(f"{context}: invalid hex in {source_name} block {block}: {exc}") from exc
    actual = _sha256(raw)
    _require(actual == sha, f"{context}: sha256 mismatch for {source_name} block {block}: {actual} != {sha}")
    return raw


def apply_mutations(data: bytes, mutations: list, context: str) -> bytes:
    _require(isinstance(mutations, list), f"{context}: mutations must be a list")
    cur = data
    for idx, change in enumerate(mutations):
        mctx = f"{context}.mutations[{idx}]"
        _require(isinstance(change, dict), f"{mctx}: mutation entry must be an object")
        _require(set(change.keys()) == {"offset", "before", "after"},
                 f"{mctx}: unexpected mutation keys {sorted(change.keys())}")
        offset = change["offset"]
        _require(isinstance(offset, int) and not isinstance(offset, bool) and offset >= 0,
                 f"{mctx}: invalid offset {offset!r}")
        for hex_key in ("before", "after"):
            _require(isinstance(change[hex_key], str), f"{mctx}: {hex_key} must be hex string")
        try:
            before = bytes.fromhex(change["before"])
            after = bytes.fromhex(change["after"])
        except ValueError as exc:
            raise CorpusLintError(f"{mctx}: invalid hex byte sequence: {exc}") from exc
        end = offset + len(before)
        _require(end <= len(cur) and cur[offset:end] == before,
                 f"{mctx}: before bytes at offset {offset} do not match expected bytes")
        cur = cur[:offset] + after + cur[end:]
    return cur


def _validate_provider_matrix(assertions: list, context: str) -> None:
    _require(isinstance(assertions, list) and len(assertions) > 0, f"{context}: assertions must be non-empty list")
    for idx, assertion in enumerate(assertions):
        actx = f"{context}.assertions[{idx}]"
        _require(isinstance(assertion, dict), f"{actx}: assertion must be object")
        if "when" in assertion:
            when = assertion["when"]
            _require(isinstance(when, dict) and set(when.keys()).issubset(PROVIDERS),
                     f"{actx}: invalid provider predicate keys {when!r}")
            for pname, pval in when.items():
                _require(isinstance(pval, bool), f"{actx}: predicate when[{pname!r}] must be boolean")
    for combo in itertools.product((False, True), repeat=len(PROVIDERS)):
        state = dict(zip(PROVIDERS, combo))
        matched = [
            a for a in assertions
            if all(state[k] == v for k, v in a.get("when", {}).items())
        ]
        _require(len(matched) >= 1, f"{context}: zero assertions apply under provider matrix {state}")


def _unique_keys(pairs):
    values = dict(pairs)
    _require(len(values) == len(pairs), "duplicate JSON key in manifest")
    return values


def _validate_expectations(assertion: dict, context: str) -> None:
    outputs = {"output_absent", "output_mutations", "authenticated_stream"}
    allowed = outputs | {"tool", "command", "exit", "stdout", "stderr", "error_code", "when", "output_from"}
    unknown = set(assertion) - allowed
    _require(not unknown, f"{context}: unknown assertion keys {sorted(unknown)}")
    for key in ("stdout", "stderr"):
        if key in assertion:
            _require(isinstance(assertion[key], str), f"{context}: {key} must be text")
    _require(not {"error_code", "stderr"} <= assertion.keys(), f"{context}: ambiguous diagnostic")
    checks = outputs.intersection(assertion)
    _require(len(checks) <= 1, f"{context}: conflicting output checks")
    _require(not checks or "$output" in assertion["command"], f"{context}: missing $output argument")
    _require("output_from" not in assertion or "output_mutations" in assertion,
             f"{context}: output_from requires output_mutations")
    if "output_absent" in assertion:
        _require(assertion["output_absent"] is True, f"{context}: output_absent must be true")
    if "authenticated_stream" in assertion:
        stream = assertion["authenticated_stream"]
        _require(isinstance(stream, dict) and set(stream) == {"identity", "chunk_sizes", "plaintext"},
                 f"{context}: invalid stream expectation")
        sizes = stream["chunk_sizes"]
        _require(isinstance(sizes, list) and all(type(size) is int and size >= 0 for size in sizes),
                 f"{context}: invalid chunk sizes")
        for name, size in (("identity", 16), ("plaintext", sum(sizes))):
            value = stream[name]
            _require(isinstance(value, str) and len(value) == 2 * size and re.fullmatch("[0-9a-f]*", value),
                     f"{context}: invalid stream {name}")


def load_manifest(manifest_path: Path):
    """Return the checked manifest, its exact digest, bound cases and lint counts."""
    bound = []
    _require(not manifest_path.is_symlink(), "symbolic manifest path")
    _require(manifest_path.is_file(), f"manifest not found: {manifest_path}")
    try:
        raw = manifest_path.read_bytes()
        manifest = json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_keys)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise CorpusLintError(f"failed parsing manifest JSON: {exc}") from exc

    _require(isinstance(manifest, dict), "manifest root must be JSON object")
    allowed_top = {"manifest_version", "spec_revision", "vectors", "not_tested"}
    _require(set(manifest) == allowed_top,
             f"unexpected top-level manifest keys: {sorted(manifest.keys())}")
    ver = manifest["manifest_version"]
    _require(isinstance(ver, int) and not isinstance(ver, bool) and ver == 1,
             f"unsupported manifest_version {ver!r}")
    spec_rev = manifest["spec_revision"]
    _require(isinstance(spec_rev, str) and SHA256_RE.fullmatch(spec_rev) is not None,
             f"invalid spec_revision {spec_rev!r}")

    vectors = manifest["vectors"]
    _require(isinstance(vectors, list) and len(vectors) > 0, "vectors must be a non-empty list")
    not_tested = manifest.get("not_tested", [])
    _require(isinstance(not_tested, list), "not_tested must be a list")

    fixtures_dir = manifest_path.parent
    case_ids: set[str] = set()
    for nt_idx, entry in enumerate(not_tested):
        _require(isinstance(entry, dict), f"not_tested[{nt_idx}] must be an object")
        nt_id = entry.get("id")
        _require(isinstance(nt_id, str) and CASE_ID_RE.fullmatch(nt_id) is not None,
                 f"invalid not_tested id {nt_id!r}")
        _require(nt_id not in case_ids, f"duplicate id across corpus: {nt_id!r}")
        case_ids.add(nt_id)

    total_assertions = 0
    for v_idx, vector in enumerate(vectors):
        vctx = f"vectors[{v_idx}]"
        _require(isinstance(vector, dict), f"{vctx}: must be object")
        required_vec = {"source", "block", "sha256", "profile", "version", "layout", "authority", "review", "cases"}
        _require(required_vec.issubset(vector.keys()),
                 f"{vctx}: missing keys {sorted(required_vec - set(vector.keys()))}")
        _require(set(vector) == required_vec, f"{vctx}: unknown vector keys {sorted(set(vector) - required_vec)}")
        for key in ("profile", "version", "layout", "authority", "review"):
            val = vector[key]
            _require(isinstance(val, str) and bool(val.strip()), f"{vctx}.{key}: must be non-empty string")
            _require(not PLACEHOLDER_MARKER_RE.search(val), f"{vctx}.{key}: placeholder marker in {val!r}")
        _require(vector["profile"] in PROFILES, f"{vctx}: unknown profile")
        _require(vector["version"] in {"1.0", "1.1"}, f"{vctx}: unsupported wire version")
        _require(vector["review"] in ALLOWED_REVIEWS,
                 f"{vctx}.review: must be one of {sorted(ALLOWED_REVIEWS)}, got {vector['review']!r}")

        base_bytes = _read_hex_source(fixtures_dir, vector, vctx)
        cases = vector["cases"]
        _require(isinstance(cases, list) and len(cases) > 0, f"{vctx}.cases: must be non-empty list")

        for c_idx, case in enumerate(cases):
            cctx = f"{vctx}.cases[{c_idx}]"
            _require(isinstance(case, dict) and "id" in case and "assertions" in case,
                     f"{cctx}: case requires 'id' and 'assertions'")
            allowed_case = {"id", "profile", "mutations", "inputs", "assertions"}
            _require(set(case) <= allowed_case, f"{cctx}: unknown case keys {sorted(set(case) - allowed_case)}")
            profile = case.get("profile", vector["profile"])
            _require(isinstance(profile, str) and profile in PROFILES, f"{cctx}: unknown case profile")
            cid = case["id"]
            _require(isinstance(cid, str) and CASE_ID_RE.fullmatch(cid) is not None,
                     f"{cctx}: invalid case id {cid!r}")
            _require(not PLACEHOLDER_MARKER_RE.search(cid), f"{cctx}: placeholder marker in id {cid!r}")
            _require(cid not in case_ids, f"duplicate case ID {cid!r}")
            case_ids.add(cid)

            case_bytes = apply_mutations(base_bytes, case.get("mutations", []), f"{cctx}({cid})")
            file_blobs = {"$input": case_bytes}

            raw_inputs = case.get("inputs", {})
            _require(isinstance(raw_inputs, dict), f"{cctx}({cid}): inputs must be object")
            for in_name, in_ref in raw_inputs.items():
                _require(isinstance(in_name, str) and in_name not in ("input", "output") and
                         INPUT_NAME_RE.fullmatch(in_name) is not None,
                         f"{cctx}({cid}): invalid auxiliary input name {in_name!r}")
                _require(isinstance(in_ref, dict) and set(in_ref) == {"source", "block", "sha256"},
                         f"{cctx}: invalid auxiliary reference {in_name!r}")
                file_blobs[f"${in_name}"] = _read_hex_source(fixtures_dir, in_ref, f"{cctx}({cid}).inputs[{in_name!r}]")

            _validate_provider_matrix(case["assertions"], f"{cctx}({cid})")
            for a_idx, assertion in enumerate(case["assertions"]):
                actx = f"{cctx}({cid}).assertions[{a_idx}]"
                _require(isinstance(assertion, dict), f"{actx}: assertion must be object")
                tool = assertion.get("tool", "cli")
                _require(tool in ALLOWED_TOOLS, f"{actx}: unknown tool {tool!r}")
                cmd = assertion.get("command")
                _require(isinstance(cmd, list) and len(cmd) > 0 and all(isinstance(x, str) for x in cmd),
                         f"{actx}: command must be non-empty string list")
                for token in cmd:
                    if token.startswith("$"):
                        _require(PLACEHOLDER_RE.fullmatch(token) is not None,
                                 f"{actx}: malformed placeholder token {token!r}")
                        _require(token == "$output" or token in file_blobs,
                                 f"{actx}: unbound command placeholder {token!r}")
                _validate_expectations(assertion, actx)
                exit_code = assertion.get("exit")
                _require(isinstance(exit_code, int) and not isinstance(exit_code, bool) and exit_code in ALLOWED_EXITS,
                         f"{actx}: invalid exit code {exit_code!r}")
                if "error_code" in assertion:
                    ec = assertion["error_code"]
                    _require(isinstance(ec, str) and ec in ERROR_CODES,
                             f"{actx}: unrecognized error_code {ec!r}")
                    _require(exit_code != 0, f"{actx}: error_code requires non-zero expected exit")
                if "output_mutations" in assertion:
                    src_placeholder = assertion.get("output_from", "$input")
                    _require(isinstance(src_placeholder, str) and src_placeholder in file_blobs,
                             f"{actx}: unknown output_from source {src_placeholder!r}")
                    apply_mutations(file_blobs[src_placeholder], assertion["output_mutations"],
                                     f"{actx}.output_mutations")
                total_assertions += 1
            inputs = {name: file_blobs[f"${name}"] for name in raw_inputs}
            bound.append((vector, case, case_bytes, inputs))

    return manifest, _sha256(raw), bound, {
        "vectors": len(vectors),
        "cases": len(case_ids),
        "assertions": total_assertions,
        "not_tested": len(not_tested),
    }


def lint_manifest(manifest_path: Path = DEFAULT_MANIFEST) -> dict:
    return load_manifest(manifest_path)[3]


def _expect_failure(tmp_manifest: Path, expected_substr: str, label: str) -> None:
    try:
        lint_manifest(tmp_manifest)
    except CorpusLintError as exc:
        if expected_substr not in str(exc):
            raise AssertionError(f"{label}: expected {expected_substr!r} in error, got {exc}") from exc
        return
    raise AssertionError(f"{label}: corrupt fixture unexpectedly passed lint_manifest")


def run_self_tests() -> None:
    sample_hex = "44 44 4d 00 01 00 01 00 01 01 01 01 01 00 11 00 00"
    sample_bytes = bytes.fromhex(sample_hex)
    sample_sha = _sha256(sample_bytes)

    def make_env(tmp_path: Path, mutate_fn) -> Path:
        fdir = tmp_path / "fixtures"
        fdir.mkdir(parents=True, exist_ok=True)
        (fdir / "sample.md").write_text(f"# Sample\n\n```text\n{sample_hex}\n```\n", encoding="utf-8")
        doc = {
            "manifest_version": 1,
            "spec_revision": "0" * 64,
            "vectors": [
                {
                    "source": "sample.md",
                    "block": 1,
                    "sha256": sample_sha,
                    "profile": "StandardDDM",
                    "version": "1.0",
                    "layout": "empty fields",
                    "authority": "BOOTSTRAP-DRAFT.md#header",
                    "review": "candidate",
                    "cases": [
                        {
                            "id": "SAMPLE-OK",
                            "assertions": [
                                {"command": ["validate", "$input"], "exit": 0, "stdout": "ok\n"}
                            ],
                        }
                    ],
                }
            ],
            "not_tested": [],
        }
        mutate_fn(fdir, doc)
        mpath = fdir / "cases.json"
        mpath.write_text(json.dumps(doc), encoding="utf-8")
        return mpath

    with tempfile.TemporaryDirectory(prefix="ddm-lint-selftest-") as td:
        base = Path(td)
        valid = make_env(base / "ok", lambda _f, _d: None)
        summary = lint_manifest(valid)
        assert summary["cases"] == 1 and summary["assertions"] == 1

        _expect_failure(make_env(base / "ver", lambda _f, d: d.__setitem__("manifest_version", 2)),
                        "manifest_version", "bad manifest_version")
        _expect_failure(make_env(base / "sha", lambda _f, d: d["vectors"][0].__setitem__("sha256", "f" * 64)),
                        "sha256 mismatch", "bad sha256")
        _expect_failure(make_env(base / "mut", lambda _f, d: d["vectors"][0]["cases"][0].__setitem__(
                            "mutations", [{"offset": 0, "before": "ff", "after": "00"}])),
                        "do not match", "bad mutation before bytes")
        _expect_failure(make_env(base / "dup", lambda _f, d: d["vectors"][0]["cases"].append(
                            {"id": "SAMPLE-OK", "assertions": [{"command": ["validate", "$input"], "exit": 0}]})),
                        "duplicate case ID", "duplicate case id")
        _expect_failure(make_env(base / "err", lambda _f, d: d["vectors"][0]["cases"][0]["assertions"][0].update(
                            {"exit": 1, "error_code": "made_up_code"})),
                        "unrecognized error_code", "unknown error_code")
        _expect_failure(make_env(base / "when", lambda _f, d: d["vectors"][0]["cases"][0]["assertions"][0].__setitem__(
                            "when", {"openssl": True})),
                        "zero assertions apply", "incomplete conditional matrix")
        _expect_failure(make_env(base / "tbd", lambda _f, d: d["vectors"][0].__setitem__("authority", "TBD")),
                        "placeholder marker", "placeholder authority")
        _expect_failure(make_env(base / "esc", lambda _f, d: d["vectors"][0].__setitem__("source", "../sample.md")),
                        "escapes fixtures dir", "path traversal")
        _expect_failure(make_env(base / "ph", lambda _f, d: d["vectors"][0]["cases"][0]["assertions"][0].__setitem__(
                            "command", ["validate", "$missing_aux"])),
                        "unbound command placeholder", "unbound placeholder")
        _expect_failure(make_env(base / "rev", lambda _f, d: d["vectors"][0].__setitem__("review", "draft")),
                        "review", "invalid review state")
        for index, (section, changes, reason) in enumerate((
            ("vector", {"extra": None}, "unknown vector keys"),
            ("vector", {"profile": "StandrdDDM"}, "unknown profile"),
            ("vector", {"version": "1.10"}, "unsupported wire version"),
            ("vector", {"source": "./sample.md"}, "escapes fixtures dir"),
            ("case", {"mutation": []}, "unknown case keys"),
            ("case", {"profile": []}, "unknown case profile"),
            ("case", {"inputs": {"aux": {"source": "sample.md", "block": 1, "sha256": sample_sha,
                                         "extra": 1}}}, "invalid auxiliary reference"),
            ("case", {"mutations": [{"offset": 0, "before": "44", "after": "45", "extra": 0}]},
             "unexpected mutation keys"),
        )):
            def change_section(_fixtures, doc):
                vector = doc["vectors"][0]
                target = vector if section == "vector" else vector["cases"][0]
                target.update(changes)
            _expect_failure(make_env(base / f"section-{index}", change_section), reason, reason)
        _expect_failure(make_env(base / "missing-id", lambda _f, doc: doc["not_tested"].append({})),
                        "invalid not_tested id", "unidentified exclusion")
        if sys.platform != "win32":
            linked = make_env(base / "linked", lambda _f, _d: None)
            alias = linked.with_name("alias.json")
            alias.symlink_to(linked.name)
            _expect_failure(alias, "symbolic manifest", "linked manifest")
            source = linked.with_name("sample.md")
            source.rename(linked.with_name("actual.md"))
            source.symlink_to("actual.md")
            _expect_failure(linked, "symbolic fixture", "linked source in same folder")
        duplicate = make_env(base / "duplicate", lambda _f, _d: None)
        duplicate.write_text('{"exit":0,"exit":1}', encoding="utf-8")
        _expect_failure(duplicate, "duplicate JSON key", "duplicate key")
        stream = {"identity": "00" * 16, "chunk_sizes": [2], "plaintext": "abcd"}
        for index, (changes, reason) in enumerate((
            ({"when": None}, "predicate keys"),
            ({"output_absnt": True}, "unknown assertion keys"),
            ({"error_code": "invalid_magic", "stderr": ""}, "ambiguous diagnostic"),
            ({"output_absent": 1}, "output_absent must be true"),
            ({"output_from": "$input"}, "output_from requires"),
            ({"output_absent": True, "output_mutations": []}, "conflicting output"),
            ({"command": ["read", "$input"], "output_absent": True}, "missing $output"),
            ({"authenticated_stream": stream | {"chunk_sizes": [True]}}, "invalid chunk sizes"),
            ({"authenticated_stream": stream | {"plaintext": "00"}}, "invalid stream plaintext"),
        )):
            def change(_fixtures, doc):
                assertion = doc["vectors"][0]["cases"][0]["assertions"][0]
                assertion.update({"command": ["write", "$input", "$output"]}, **changes)
            _expect_failure(make_env(base / f"expectation-{index}", change), reason, reason)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST, help="path to cases.json")
    parser.add_argument("--self-test", action="store_true", help="run lint self-tests against corrupt fixtures")
    args = parser.parse_args()
    try:
        if args.self_test:
            run_self_tests()
            print("lint_corpus self-test: PASS")
        stats = lint_manifest(args.manifest)
        print(f"corpus lint OK: {stats['vectors']} vectors, {stats['cases']} cases, "
              f"{stats['assertions']} assertions, {stats['not_tested']} not_tested")
        return 0
    except (CorpusLintError, AssertionError) as exc:
        print(f"corpus lint FAILED: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
