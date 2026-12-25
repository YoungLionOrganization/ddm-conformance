# SPDX-License-Identifier: LGPL-3.0-only
"""Reconcile passing, provider-verified candidate reports against this checkout."""

import argparse
import json
from pathlib import Path
import re

from lint_corpus import PROVIDERS
import run_vectors


def require(condition, message):
    if not condition:
        raise ValueError(message)


def same_json(left, right):
    # Python considers True, 1 and 1.0 equal. Reports must preserve JSON types.
    return json.dumps(left, sort_keys=True, allow_nan=False) == json.dumps(right, sort_keys=True, allow_nan=False)


def audit_observation(assertion, observed, data, inputs, label):
    sources = {"$input": data, **{f"${name}": value for name, value in inputs.items()}}
    require(observed.get("inputs_after_sha256") == {k: run_vectors.digest(v) for k, v in sources.items()},
            f"{label}: missing or changed fixture input after operation")
    require(type(observed["exit"]) is int and observed["exit"] == assertion["exit"],
            f"{label}: unexpected exit")
    require(observed["stdout"] == assertion.get("stdout", ""), f"{label}: unexpected stdout")
    if "error_code" in assertion:
        match = run_vectors.DIAGNOSTIC.fullmatch(observed["stderr"])
        require(match and match[1] == assertion["error_code"], f"{label}: incorrect diagnostic")
    else:
        require(observed["stderr"] == assertion.get("stderr", ""), f"{label}: unexpected stderr")
    require("output_error" not in observed and "first_different_byte" not in observed,
            f"{label}: output mismatch recorded on passing operation")
    if assertion.get("output_absent"):
        require(observed["output_exists"] is False, f"{label}: output should be absent")
    if "output_mutations" in assertion:
        source = assertion.get("output_from", "$input")
        original = data if source == "$input" else inputs[source.removeprefix("$")]
        wanted = run_vectors.digest(run_vectors.mutate(original, assertion["output_mutations"]))
        require(observed["output_sha256"] == observed["expected_output_sha256"] == wanted,
                f"{label}: incorrect output digest")


def audit(report):
    manifest, digest, cases = run_vectors.load_cases()
    require(type(report["report_version"]) is int and report["report_version"] == 1 and report["manifest_sha256"] == digest
            and report["spec_revision"] == manifest["spec_revision"], "report or corpus revision mismatch")
    require(report.get("runner_sha256") == run_vectors.digest(Path(run_vectors.__file__).read_bytes()),
            "runner digest mismatch")
    require(report.get("validator_sha256") == run_vectors.validator_digest(), "validator digest mismatch")
    require(same_json(report.get("stream_limit_bytes"), run_vectors.STREAM_LIMIT), "stream limit mismatch")
    require(same_json(report.get("execution_timeout_seconds"), run_vectors.EXECUTION_TIMEOUT),
            "execution timeout mismatch")
    require(not manifest["not_tested"], "manifest contains untested cases")
    flags = report["providers"]
    require(set(flags) == set(PROVIDERS) and all(type(v) is bool for v in flags.values()),
            "invalid provider flags")
    for tool in ("cli", "adapter"):
        actual = report["observed_providers"][tool]
        require(actual == flags and all(type(v) is bool for v in actual.values()),
                f"{tool} provider mismatch")
        require(re.fullmatch("[0-9a-f]{64}", report[f"{tool}_sha256"]), f"missing {tool} digest")

    results = report["cases"]
    by_id = {result["id"]: result for result in results}
    require(len(by_id) == len(results) and set(by_id) == {case["id"] for _, case, *_ in cases},
            "missing, duplicate or unknown case")
    seen = set()
    for vector, case, data, inputs in cases:
        identity = case["id"]
        result = by_id[identity]
        metadata = {key: vector[key] for key in ("layout", "version", "review", "source", "block", "authority")}
        metadata.update(profile=case.get("profile", vector["profile"]), status="PASS",
                        input_sha256=run_vectors.digest(data),
                        auxiliary_sha256={name: run_vectors.digest(value) for name, value in inputs.items()})
        require(all(same_json(result[key], value) for key, value in metadata.items()), f"{identity}: case mismatch")
        selected = {}
        excluded = {}
        for index, assertion in enumerate(case["assertions"]):
            when = assertion.get("when", {})
            if when.items() <= flags.items():
                selected[index] = assertion
            else:
                excluded[index] = when
        operations = result["operations"]
        skipped = result["excluded_assertions"]
        require(selected and len(operations) == len(selected) and len(skipped) == len(excluded),
                f"{identity}: incorrect operation count")
        for op in operations:
            index = op["assertion_index"]
            require(type(index) is int and index in selected and op["status"] == "PASS" and "error" not in op,
                    f"{identity}: inconsistent operation {index}")
            assertion = selected.pop(index)
            require(same_json(assertion, op["expected"]), f"{identity}: assertion mismatch {index}")
            audit_observation(assertion, op["observed"], data, inputs, f"{identity}[{index}]")
            seen.add((identity, index))
        for entry in skipped:
            index = entry["assertion_index"]
            require(type(index) is int and index in excluded and same_json(excluded.pop(index), entry["when"])
                    and entry["reason"] == "provider mismatch", f"{identity}: invalid exclusion {index}")
    require(same_json(report["summary"], run_vectors.status_counts(results)), "incorrect summary")
    require(same_json(report.get("coverage"), run_vectors.coverage_rows(results)), "incorrect coverage rows")
    require(same_json(report.get("operation_matrix"), run_vectors.operation_matrix(results)),
            "incorrect operation matrix")
    return seen


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reports", type=Path, nargs="+")
    parser.add_argument("--implementation-revision", required=True)
    args = parser.parse_args()
    if not re.fullmatch(r"[a-f0-9]{40}|[a-f0-9]{64}", args.implementation_revision):
        parser.error("supply a full implementation commit hash")
    covered = set()
    try:
        for path in args.reports:
            report = json.loads(path.read_bytes(), object_pairs_hook=run_vectors.unique_keys)
            require(report["implementation_revision"] == args.implementation_revision, "unexpected implementation")
            covered.update(audit(report))
        _, _, cases = run_vectors.load_cases()
        missing = [(case["id"], i) for _, case, *_ in cases
                   for i in range(len(case["assertions"])) if (case["id"], i) not in covered]
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        parser.error(f"{path}: {error}")
    if missing:
        parser.error(f"unobserved assertions: {missing}")
    print(f"Candidate coverage: {len(cases)} cases, {len(covered)} distinct assertions")


if __name__ == "__main__":
    main()
