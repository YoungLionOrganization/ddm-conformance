# SPDX-License-Identifier: GPL-3.0-only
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


def audit(report):
    manifest, digest, cases = run_vectors.load_cases()
    require(report["report_version"] == 1 and report["manifest_sha256"] == digest
            and report["spec_revision"] == manifest["spec_revision"], "report or corpus revision mismatch")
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
        require(all(result[key] == value for key, value in metadata.items()), f"{identity}: case mismatch")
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
            require(type(index) is int and index in selected and selected.pop(index) == op["expected"]
                    and op["status"] == "PASS" and op["observed"]["exit"] == op["expected"]["exit"],
                    f"{identity}: inconsistent operation {index}")
            seen.add((identity, index))
        for entry in skipped:
            index = entry["assertion_index"]
            require(type(index) is int and index in excluded and excluded.pop(index) == entry["when"]
                    and entry["reason"] == "provider mismatch", f"{identity}: invalid exclusion {index}")
    require(report["summary"] == run_vectors.status_counts(results), "incorrect summary")
    if "coverage" in report:
        require(report["coverage"] == run_vectors.coverage_rows(results), "incorrect coverage rows")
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
