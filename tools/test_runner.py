# SPDX-License-Identifier: LGPL-3.0-only

"""Self-test tools/run_vectors.py using mock executables and synthetic failing inputs.

Notice: Mock tests exercise runner mechanics (crash, hang, digest mismatch,
conditional branching, error parsing, missing adapter, report output); they are
NOT DDM specification conformance evidence.
"""

import hashlib
from io import BytesIO
import itertools
import json
import os
from pathlib import Path
import shutil
import stat
import sys
import tempfile
from unittest.mock import patch
from zipfile import ZipFile


TOOLS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS_DIR))

import audit_coverage  # noqa: E402
import export_inputs  # noqa: E402
import lint_corpus  # noqa: E402
import run_vectors  # noqa: E402


def _make_executable(path: Path, body: str) -> Path:
    path.write_text(body, encoding="utf-8")
    mode = path.stat().st_mode
    path.chmod(mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
    return path


def _setup_fixture_env(tmp_dir: Path, vectors: list) -> tuple[Path, Path, dict]:
    fdir = tmp_dir / "fixtures"
    fdir.mkdir(parents=True, exist_ok=True)
    sample_hex = "44 44 4d 00 01 00 01 00 01 01 01 01 01 00 11 00 00"
    (fdir / "sample.md").write_text(f"# Sample\n\n```text\n{sample_hex}\n```\n", encoding="utf-8")
    raw = bytes.fromhex(sample_hex)
    for vec in vectors:
        vec.setdefault("source", "sample.md")
        vec.setdefault("block", 1)
        vec.setdefault("sha256", hashlib.sha256(raw).hexdigest())
        vec.setdefault("profile", "StandardDDM")
        vec.setdefault("version", "1.0")
        vec.setdefault("layout", "mock")
        vec.setdefault("authority", "BOOTSTRAP-DRAFT.md#header")
        vec.setdefault("review", "candidate")
    manifest = {
        "manifest_version": 1,
        "spec_revision": "0" * 64,
        "vectors": vectors,
        "not_tested": [],
    }
    mpath = fdir / "cases.json"
    mpath.write_text(json.dumps(manifest), encoding="utf-8")
    return mpath, fdir, manifest


def test_dictionary_repack_bytes() -> None:
    _, _, cases = run_vectors.load_cases()
    vector, case, data, _ = next(row for row in cases if row[1]["id"] == "PCK-DICTIONARY-REPACK")
    assertion = next(a for a in case["assertions"] if a["command"][0] == "repack")
    worksheet = (run_vectors.MANIFEST.parent / vector["source"]).read_text(encoding="utf-8")
    expected = bytes.fromhex(lint_corpus.HEX_BLOCK.findall(worksheet)[1])
    assert len(expected) == 36
    assert run_vectors.mutate(data, assertion["output_mutations"]) == expected
    offsets = [int.from_bytes(expected[i:i + 2], "little") for i in range(23, 31, 2)]
    assert offsets[0] == 0 and offsets[-1] == len(expected[31:])
    assert [expected[31 + a:31 + b] for a, b in zip(offsets, offsets[1:])] == [b"BC", b"A", b"BC"]


def test_input_package() -> None:
    expected = export_inputs.build()
    assert expected == export_inputs.build()
    manifest, checksum, cases = run_vectors.load_cases()
    with ZipFile(BytesIO(expected)) as package:
        index = json.loads(package.read("index.json"))
        assert index["manifest_sha256"] == checksum
        assert index["spec_revision"] == manifest["spec_revision"]
        assert len(index["cases"]) == len(cases)
        paths = ["index.json"]
        for entry, (vector, case, data, inputs) in zip(index["cases"], cases):
            assert entry["id"] == case["id"] and entry["review"] == vector["review"]
            assert entry["profile"] == case.get("profile", vector["profile"])
            payloads = {"$input": data, **{"$" + name: value for name, value in inputs.items()}}
            assert entry["files"].keys() == payloads.keys()
            for name, content in payloads.items():
                member = entry["files"][name]
                assert member["size"] == len(content)
                assert member["sha256"] == hashlib.sha256(content).hexdigest()
                assert package.read(member["path"]) == content
                paths.append(member["path"])
        assert package.namelist() == sorted(paths)
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "inputs.zip"
        export_inputs.publish(path, expected)
        try:
            export_inputs.publish(path, b"replacement")
        except FileExistsError:
            pass
        else:
            raise AssertionError("replaced existing evidence")
        export_inputs.verify(path, expected)
        for bad in (expected[:-1], expected + b"!", b"!" + expected[1:]):
            path.write_bytes(bad)
            try:
                export_inputs.verify(path, expected)
            except ValueError:
                continue
            raise AssertionError("accepted altered input package")


def test_provider_selection() -> None:
    # Exercise every flag combination without executing either binary.
    _, _, cases = run_vectors.load_cases()
    names = lint_corpus.PROVIDERS
    for flags in itertools.product((False, True), repeat=len(names)):
        providers = dict(zip(names, flags))
        with tempfile.TemporaryDirectory() as directory:
            for vector, case, data, inputs in cases:
                result = run_vectors.run_case({"cli": None, "adapter": None}, Path(directory),
                                              vector, case, data, inputs, providers)
                assert result["status"] == "NOT_TESTED"
                selected = result["operations"]
                excluded = result["excluded_assertions"]
                entries = selected + excluded
                assertions = case["assertions"]
                assert sorted(e["assertion_index"] for e in entries) == list(range(len(assertions)))
                for entry in selected:
                    expected = assertions[entry["assertion_index"]]
                    assert entry["expected"] == expected
                    assert expected.get("when", {}).items() <= providers.items()
                for entry in excluded:
                    when = assertions[entry["assertion_index"]]["when"]
                    assert entry["reason"] == "provider mismatch"
                    assert entry["when"] == when
                    assert not when.items() <= providers.items()


def test_coverage_groups() -> None:
    case = {"profile": "StandardDDM", "layout": "field", "version": "1.0",
            "review": "candidate", "status": "PASS"}
    rows = run_vectors.coverage_rows([case, {**case, "review": "approved"},
                                      {**case, "version": "1.1"}, {**case, "layout": "list"},
                                      {"id": "UNASSIGNED", "status": "NOT_TESTED"}])
    assert len(rows) == 5
    assert rows[-1]["profile"] is None and rows[-1]["cases"]["NOT_TESTED"] == 1
    assert sum(rows[-1]["operations"].values()) == 0


def test_operation_matrix() -> None:
    def op(command, status="PASS", exit_code=0):
        return {"expected": {"command": [command], "exit": exit_code}, "status": status}

    case = {"profile": "StandardDDM", "version": "1.0", "review": "candidate", "layout": "a|b"}
    rows = run_vectors.operation_matrix([
        {**case, "operations": [op("validate", exit_code=1), op("analyze"), op("field")]},
        {**case, "operations": [op("field", "NOT_TESTED"), op("convert")]},
        {**case, "version": "1.1", "operations": [op("list-one"), op("list-empty", "FAIL"),
                                                 op("validate", "ERROR")]},
        {**case, "profile": "MappedDDM", "operations": []},
    ])
    assert len(rows) == 3
    first = rows[0]["cells"]
    assert first["read"]["status"] == "NOT_TESTED" and first["read"]["counts"]["PASS"] == 1
    assert first["write"]["status"] == "NOT_TESTED" and not sum(first["write"]["counts"].values())
    assert first["validate"]["expected_nonzero"] == 1 and first["other"]["counts"]["PASS"] == 2
    assert rows[1]["cells"]["write"]["status"] == "FAIL"
    assert rows[1]["cells"]["validate"]["status"] == "ERROR"
    assert all(cell["status"] == "NOT_TESTED" for cell in rows[2]["cells"].values())
    markdown = run_vectors.render_matrix(rows, {"openssl": True, "zstd": False})
    assert "a&#124;b" in markdown and "NOT_TESTED 2 (0)" in markdown and "PASS 1 (1)" in markdown
    assert "openssl" in markdown and "zstd" not in markdown

    # Direct stream checks include negative branches. An edit does not
    # demonstrate independent encoding of the whole profile.
    direct = run_vectors.operation_matrix([{**case, "operations": [
        op("read-bytes-field"), op("forward-bytes-field"), op("indexed-field", exit_code=1),
        op("write-bytes-fields"), op("write-bytes-limit", exit_code=1),
        op("write-bytes-short", exit_code=1), op("grow-schema-string-1"),
    ]}])[0]["cells"]
    assert direct["read"]["counts"]["PASS"] == 3 and direct["read"]["expected_nonzero"] == 1
    assert direct["write"]["counts"]["PASS"] == 3 and direct["write"]["expected_nonzero"] == 2
    assert direct["other"]["counts"]["PASS"] == 1
    lazy = run_vectors.operation_matrix([{**case, "profile": "LazyDDM", "operations": [
        op("lazy-clear"), op("lazy-cancel-source", exit_code=1),
        op("lazy-blob-recheck", exit_code=1), op("lazy-hit-limit", exit_code=1),
    ]}])[0]["cells"]
    assert lazy["read"]["counts"]["PASS"] == 4 and lazy["read"]["expected_nonzero"] == 3


def test_utf8_diagnostic() -> None:
    with patch("run_vectors.run_bounded") as run:
        result = run.return_value
        result.stdout = ""
        result.returncode = 1
        assertion = {"command": ["validate"], "exit": 1, "error_code": "invalid_utf8"}
        for diagnostic in ("invalid_utf8 at byte 31\n", "invalid_utf8 at byte 43 in field 4\n"):
            result.stderr = diagnostic
            assert run_vectors.check(Path("cli"), {}, assertion)["status"] == "PASS"
        for diagnostic in ("invalid_utf at byte 31\n", "invalid_utf8 at byte 31\nextra\n"):
            result.stderr = diagnostic
            assert run_vectors.check(Path("cli"), {}, assertion)["status"] == "FAIL"


def test_bounded_capture() -> None:
    with patch.object(run_vectors, "STREAM_LIMIT", 64):
        command = [sys.executable, "-c", "import sys; print('x'*64, end=''); sys.stderr.write('y'*64)"]
        result = run_vectors.run_bounded(command)
        assert result.returncode == 0 and result.stdout == "x" * 64 and result.stderr == "y" * 64
        for name in ("stdout", "stderr"):
            code = f"import sys; sys.{name}.write('x'*65); sys.{name}.flush()"
            result = run_vectors.check(sys.executable, {}, {"command": ["-c", code], "exit": 0})
            assert result["status"] == "ERROR" and name + " exceeded 64 bytes" in result["error"]
        bad = run_vectors.check(sys.executable, {}, {
            "command": ["-c", "import sys; sys.stdout.buffer.write(bytes([255]))"], "exit": 0})
        assert bad["status"] == "ERROR"


def test_report_destinations() -> None:
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        source = root / "fixture.md"
        source.write_bytes(b"fixture")
        alias = root / "alias"
        os.link(source, alias)
        report = root / "report.json"
        matrix = root / "matrix.md"
        invalid = [(source, None), (None, alias), (report, report), (root, None)]
        if sys.platform != "win32":
            linked = root / "linked"
            linked.symlink_to("missing")
            invalid.append((linked, None))
        for pair in invalid:
            try:
                run_vectors.check_destinations(pair, [source, None])
            except ValueError:
                continue
            raise AssertionError(f"accepted unsafe report paths {pair}")
        report.write_bytes(b"prior")
        run_vectors.check_destinations((report, matrix), [source])
        with patch.object(Path, "replace", side_effect=OSError("publication failed")):
            try:
                run_vectors.write_result(report, "partial")
            except OSError:
                pass
            else:
                raise AssertionError("missed report publication failure")
        assert report.read_bytes() == b"prior"
        run_vectors.write_result(report, "new")
        assert report.read_bytes() == b"new" and source.read_bytes() == b"fixture"


def test_bounded_output() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        source = Path(tmp) / "input"
        output = Path(tmp) / "output"
        source.write_bytes(b"abc")
        files = {"$input": source, "$output": output}
        assertion = {"command": ["-c", "pass"], "exit": 0, "output_mutations": []}

        output.write_bytes(b"abc")
        assert run_vectors.check(sys.executable, files, assertion)["status"] == "PASS"
        output.write_bytes(b"ab")
        short = run_vectors.check(sys.executable, files, assertion)
        assert short["status"] == "FAIL" and short["observed"]["first_different_byte"] == 2
        with output.open("wb") as stream:
            stream.truncate(1 << 20)
        with patch.object(Path, "open", side_effect=AssertionError("oversize file opened")):
            try:
                run_vectors.read_output(output, 3)
            except ValueError as error:
                assert "exceeds" in str(error)
            else:
                raise AssertionError("accepted oversized writer output")
        assert run_vectors.check(sys.executable, files, assertion)["status"] == "FAIL"
        output.unlink()
        if sys.platform != "win32":
            output.symlink_to(source)
            assert run_vectors.check(sys.executable, files, assertion)["status"] == "FAIL"
            source.unlink()
            absent = {"command": ["-c", "pass"], "exit": 0, "output_absent": True}
            assert run_vectors.check(sys.executable, files, absent)["status"] == "FAIL"

    # 57-byte header, two 49-byte frame headers, eight payload bytes.
    assert run_vectors.authenticated_output_limit({"chunk_sizes": [3, 5]}) == 163


def test_audited_rejection() -> None:
    assertion = {"exit": 1, "error_code": "invalid_utf8", "output_absent": True}
    observed = {"exit": 1, "stdout": "", "stderr": "invalid_utf8 at byte 31 in field 4\n",
                "output_exists": False, "inputs_after_sha256": {"$input": run_vectors.digest(b"")}}
    audit_coverage.audit_observation(assertion, observed, b"", {}, "rejection")
    for invalid in ({"output_exists": True}, {"output_exists": 0},
                    {"stderr": "invalid_magic at byte 31\n"}, {"stderr": observed["stderr"] + "extra\n"}):
        try:
            audit_coverage.audit_observation(assertion, {**observed, **invalid}, b"", {}, "rejection")
        except ValueError:
            continue
        raise AssertionError("accepted inconsistent rejection")


def test_provider_probe() -> None:
    flags = dict.fromkeys(lint_corpus.PROVIDERS, False)
    with patch("run_vectors.run_bounded") as run:
        result = run.return_value
        result.returncode = 0
        result.stdout = json.dumps(flags)
        assert run_vectors.probe_providers(Path("cli"), flags) == flags
        duplicate = '{"lz4": true, ' + json.dumps(flags)[1:]
        for invalid in (duplicate, "{}", "bad JSON", "[]", json.dumps({**flags, "lz4": 0}),
                        json.dumps({**flags, "zstd": True}), json.dumps({**flags, "extra": False})):
            result.stdout = invalid
            try:
                run_vectors.probe_providers(Path("cli"), flags)
            except ValueError:
                continue
            raise AssertionError(f"accepted invalid capabilities: {invalid}")


def test_runner_behaviors() -> None:
    lint_corpus.run_self_tests()

    orig_manifest = run_vectors.MANIFEST
    orig_argv = list(sys.argv)
    try:
        with tempfile.TemporaryDirectory(prefix="ddm-runner-selftest-") as td:
            root = Path(td)
            capabilities = json.dumps(dict.fromkeys(lint_corpus.PROVIDERS, False) | {"openssl": True})
            probe = f"if sys.argv[1] == 'providers': print({capabilities!r}); sys.exit(0)\n"
            mock_cli = _make_executable(
                root / "mock-cli.py",
                "#!/usr/bin/env python3\n"
                "import pathlib, sys, time\n"
                f"{probe}"
                "cmd = sys.argv[1]\n"
                "if cmd == 'ok':\n"
                "    print('Valid mock'); sys.exit(0)\n"
                "if cmd == 'write-good':\n"
                "    data = pathlib.Path(sys.argv[2]).read_bytes()\n"
                "    pathlib.Path(sys.argv[3]).write_bytes(b'X' + data[1:])\n"
                "    print('wrote'); sys.exit(0)\n"
                "if cmd == 'damage':\n"
                "    pathlib.Path(sys.argv[2]).write_bytes(b'bad')\n"
                "    sys.exit(0)\n"
                "if cmd == 'remove':\n"
                "    pathlib.Path(sys.argv[2]).unlink()\n"
                "    sys.stderr.write('invalid_structure at byte 0\\n'); sys.exit(1)\n"
                "if cmd == 'write-bad':\n"
                "    data = pathlib.Path(sys.argv[2]).read_bytes()\n"
                "    pathlib.Path(sys.argv[3]).write_bytes(data[:2] + b'\\xff' + data[3:])\n"
                "    print('wrote'); sys.exit(0)\n"
                "if cmd == 'write-when-forbidden':\n"
                "    pathlib.Path(sys.argv[2]).write_bytes(b'bad')\n"
                "    sys.stderr.write('invalid_structure at byte 0\\n'); sys.exit(1)\n"
                "if cmd == 'bad-err':\n"
                "    sys.stderr.write('truncated_input at byte 1\\n'); sys.exit(1)\n"
                "if cmd == 'crash':\n"
                "    sys.exit(139)\n"
                "if cmd == 'hang':\n"
                # Only this command should exceed the production deadline.
                # Interpreter startup alone may need over a second on busy hosts.
                f"    time.sleep({run_vectors.EXECUTION_TIMEOUT * 3}); sys.exit(0)\n"
                "sys.exit(2)\n",
            )
            mock_adapter = _make_executable(
                root / "mock-adapter.py",
                "#!/usr/bin/env python3\n"
                "import sys\n"
                f"{probe}"
                "if sys.argv[1] == 'adapter-ok':\n"
                "    print('adapter ok'); sys.exit(0)\n"
                "sys.stderr.write('provider_unavailable at byte 0\\n'); sys.exit(1)\n",
            )

            # A correct exit or diagnostic cannot excuse a damaged source.
            for command, key, code in (("damage", "$input", 0), ("remove", "$base", 1)):
                assertion = {"command": [command, key], "exit": code}
                if code:
                    assertion["error_code"] = "invalid_structure"
                case = {"id": command, "assertions": [assertion, {"command": ["ok"], "exit": 0}]}
                vector = dict(profile="DeltaDDM", version="1.1", layout="mock", source="sample.md",
                              block=1, authority="mock", review="candidate")
                result = run_vectors.run_case({"cli": mock_cli}, root, vector, case, b"abc", {"base": b"abc"}, {})
                first, second = result["operations"]
                assert result["status"] == first["status"] == "FAIL"
                assert first["observed"]["inputs_after_sha256"][key] != run_vectors.digest(b"abc")
                assert second["status"] == "NOT_TESTED"

            # 1. Passing suite + report verification:
            mpath, _, _ = _setup_fixture_env(root / "pass_suite", [{
                "cases": [
                    {
                        "id": "PASS-CLI",
                        "assertions": [
                            {"command": ["ok", "$input"], "exit": 0, "stdout": "Valid mock\n"},
                            {"command": ["write-good", "$input", "$output"], "exit": 0, "stdout": "wrote\n",
                             "output_mutations": [{"offset": 0, "before": "44", "after": "58"}]},
                        ],
                    },
                    {
                        "id": "PASS-CONDITIONAL-ADAPTER",
                        "profile": "BlobDDM",
                        "assertions": [
                            {"tool": "adapter", "command": ["adapter-ok", "$input"], "exit": 0,
                             "stdout": "adapter ok\n", "when": {"openssl": True}},
                            {"tool": "adapter", "command": ["adapter-off", "$input"], "exit": 1,
                             "error_code": "provider_unavailable", "when": {"openssl": False}},
                        ],
                    },
                ],
            }])
            report_path = root / "pass-report.json"
            matrix_path = root / "pass-matrix.md"
            run_vectors.MANIFEST = mpath
            sys.argv = ["run_vectors.py", "--cli", str(mock_cli), "--adapter", str(mock_adapter),
                        "--verify-providers", "--openssl", "--implementation-revision", "mockrev",
                        "--matrix", str(matrix_path), "--report", str(report_path)]
            assert run_vectors.main() == 0
            report = json.loads(report_path.read_text(encoding="utf-8"))
            assert matrix_path.read_text(encoding="utf-8") == run_vectors.render_matrix(
                report["operation_matrix"], report["providers"])
            assert report["summary"] == {"PASS": 2, "FAIL": 0, "ERROR": 0, "NOT_TESTED": 0}
            assert audit_coverage.audit(report) == {("PASS-CLI", 0), ("PASS-CLI", 1),
                                                      ("PASS-CONDITIONAL-ADAPTER", 0)}
            for change in (
                lambda r: r["operation_matrix"][0]["cells"]["read"].update(status="PASS"),
                lambda r: r.update(report_version=True),
                lambda r: r.pop("coverage"),
                lambda r: r.pop("operation_matrix"),
                lambda r: r.pop("runner_sha256"),
                lambda r: r.pop("validator_sha256"),
                lambda r: r.update(validator_sha256="0" * 64),
                lambda r: r.update(runner_sha256="0" * 64),
                lambda r: r.pop("stream_limit_bytes"),
                lambda r: r.update(stream_limit_bytes=run_vectors.STREAM_LIMIT + 1),
                lambda r: r.pop("execution_timeout_seconds"),
                lambda r: r.update(execution_timeout_seconds=run_vectors.EXECUTION_TIMEOUT + 1),
                lambda r: r.update(execution_timeout_seconds=float(run_vectors.EXECUTION_TIMEOUT)),
                lambda r: r["cases"][0]["operations"][0]["observed"].update(stdout="wrong"),
                lambda r: r["cases"][0]["operations"][0]["observed"].update(stderr="unexpected"),
                lambda r: r["cases"][0]["operations"][0]["observed"].update(exit=False),
                lambda r: r["cases"][0]["operations"][0]["expected"].update(exit=False),
                lambda r: r["cases"][0]["operations"][1]["observed"].update(output_sha256="0" * 64,
                                                                            expected_output_sha256="0" * 64),
                lambda r: r["cases"][0]["operations"][1]["observed"].update(first_different_byte=0),
                lambda r: r["cases"][0]["operations"][0]["observed"].pop("inputs_after_sha256"),
                lambda r: r["cases"][0]["operations"][0]["observed"]["inputs_after_sha256"].clear(),
                lambda r: r.update(manifest_sha256="0" * 64),
                lambda r: r["cases"].pop(),
                lambda r: r["cases"].append(r["cases"][0]),
                lambda r: r["cases"][0].update(review="approved"),
                lambda r: r["cases"][0]["operations"][1].update(assertion_index=0),
                lambda r: r["cases"][1]["excluded_assertions"].clear(),
                lambda r: r["observed_providers"]["adapter"].update(openssl=False),
                lambda r: r["coverage"][0]["cases"].update(PASS=99),
            ):
                altered = json.loads(report_path.read_text(encoding="utf-8"))
                change(altered)
                try:
                    audit_coverage.audit(altered)
                except ValueError:
                    continue
                raise AssertionError("accepted inconsistent coverage")
            rows = report["coverage"]
            assert len(rows) == 2
            assert rows[0]["profile"] == "StandardDDM" and rows[0]["layout"] == "mock"
            assert rows[0]["cases"]["PASS"] == 1 and rows[0]["operations"]["PASS"] == 2
            assert rows[1]["profile"] == "BlobDDM" and rows[1]["review"] == "candidate"
            assert rows[1]["operations"]["PASS"] == 1 and rows[1]["excluded_assertions"] == 1
            assert report["execution_timeout_seconds"] == run_vectors.EXECUTION_TIMEOUT
            assert report["providers"]["openssl"] is True
            assert report["observed_providers"] == {"cli": report["providers"], "adapter": report["providers"]}
            assert report["cases"][1]["operations"][0]["assertion_index"] == 0
            assert report["cases"][1]["excluded_assertions"] == [
                {"assertion_index": 1, "when": {"openssl": False}, "reason": "provider mismatch"}
            ]
            assert report["implementation_revision"] == "mockrev"

            with patch("run_vectors.run_case") as execute:
                sys.argv.remove("--openssl")
                try:
                    run_vectors.main()
                except SystemExit as error:
                    assert error.code == 2
                else:
                    raise AssertionError("mismatched provider flags accepted")
                execute.assert_not_called()

            # 2. Missing adapter yields NOT_TESTED cleanly without failure exit code:
            run_vectors.MANIFEST = mpath
            report_nt = root / "nt-report.json"
            sys.argv = ["run_vectors.py", "--cli", str(mock_cli), "--report", str(report_nt)]
            assert run_vectors.main() == 0
            nt = json.loads(report_nt.read_text(encoding="utf-8"))
            assert nt["coverage"][1]["operations"]["NOT_TESTED"] == 1
            assert nt["coverage"][1]["cases"]["NOT_TESTED"] == 1
            nt_summary = nt["summary"]
            assert nt_summary == {"PASS": 1, "FAIL": 0, "ERROR": 0, "NOT_TESTED": 1}

            # 3. Failing & error cases (wrong output digest, missing output, violated output_absent, wrong error_code, crash, hang, empty when):
            mfail, _, _ = _setup_fixture_env(root / "fail_suite", [{
                "cases": [
                    {
                        "id": "FAIL-WRONG-DIGEST",
                        "assertions": [{"command": ["write-bad", "$input", "$output"], "exit": 0, "stdout": "wrote\n",
                                        "output_mutations": [{"offset": 0, "before": "44", "after": "58"}]}],
                    },
                    {
                        "id": "FAIL-MISSING-OUTPUT",
                        "assertions": [{"command": ["ok", "$input", "$output"], "exit": 0, "stdout": "Valid mock\n",
                                        "output_mutations": []}],
                    },
                    {
                        "id": "FAIL-OUTPUT-PRESENT",
                        "assertions": [{"command": ["write-when-forbidden", "$output"], "exit": 1,
                                        "error_code": "invalid_structure", "output_absent": True}],
                    },
                    {
                        "id": "FAIL-WRONG-ERR",
                        "assertions": [{"command": ["bad-err", "$input"], "exit": 1, "error_code": "invalid_magic"}],
                    },
                    {
                        "id": "ERR-CRASH",
                        "assertions": [{"command": ["crash"], "exit": 0}],
                    },
                    {
                        "id": "ERR-HANG",
                        "assertions": [{"command": ["hang"], "exit": 0}],
                    },
                ],
            }])
            run_vectors.MANIFEST = mfail
            report_fail = root / "fail-report.json"
            sys.argv = ["run_vectors.py", "--cli", str(mock_cli), "--report", str(report_fail)]
            assert run_vectors.main() == 1
            rep_f = json.loads(report_fail.read_text(encoding="utf-8"))
            assert rep_f["coverage"][0]["cases"] == rep_f["summary"]
            assert rep_f["coverage"][0]["operations"]["FAIL"] == 4
            assert rep_f["coverage"][0]["operations"]["ERROR"] == 2
            assert rep_f["coverage"][0]["excluded_assertions"] == 0
            by_id = {c["id"]: c for c in rep_f["cases"]}
            assert by_id["FAIL-WRONG-DIGEST"]["status"] == "FAIL"
            assert by_id["FAIL-WRONG-DIGEST"]["operations"][0]["observed"]["first_different_byte"] == 0
            assert by_id["FAIL-MISSING-OUTPUT"]["status"] == "FAIL"
            assert by_id["FAIL-OUTPUT-PRESENT"]["status"] == "FAIL"
            assert by_id["FAIL-OUTPUT-PRESENT"]["operations"][0]["observed"]["output_exists"] is True
            assert by_id["FAIL-WRONG-ERR"]["status"] == "FAIL"
            assert by_id["ERR-CRASH"]["status"] == "ERROR"
            assert by_id["ERR-HANG"]["status"] == "ERROR"
            assert "timed out" in by_id["ERR-HANG"]["operations"][0]["error"]
            # Reject incomplete provider branches during loading, before any command runs.
            incomplete = {"id": "ERR-NO-MATCHING-WHEN",
                          "assertions": [{"command": ["ok"], "exit": 0, "when": {"openssl": True}}]}
            invalid, _, _ = _setup_fixture_env(root / "no_matching", [{"cases": [incomplete]}])
            run_vectors.MANIFEST = invalid
            try:
                run_vectors.load_cases()
            except lint_corpus.CorpusLintError as error:
                assert "zero assertions apply" in str(error)
            else:
                raise AssertionError("loaded incomplete provider branches")

            # 4. Real corrupt manifest digest triggers SystemExit(2) from parser.error:
            (root / "pass_suite" / "fixtures" / "sample.md").write_text(
                "# Corrupt\n\n```text\n00 11 22\n```\n", encoding="utf-8")
            run_vectors.MANIFEST = mpath
            sys.argv = ["run_vectors.py", "--cli", str(mock_cli)]
            try:
                run_vectors.main()
                raise AssertionError("corrupt digest did not reject run_vectors execution")
            except SystemExit as exc:
                assert exc.code != 0
    finally:
        run_vectors.MANIFEST = orig_manifest
        sys.argv = orig_argv


def main() -> int:
    test_dictionary_repack_bytes()
    test_input_package()
    test_provider_selection()
    test_coverage_groups()
    test_operation_matrix()
    test_utf8_diagnostic()
    test_bounded_capture()
    test_report_destinations()
    test_bounded_output()
    test_audited_rejection()
    test_provider_probe()
    test_runner_behaviors()
    print("runner self-tests: PASS (mock checks verify runner logic only, not DDM conformance)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
