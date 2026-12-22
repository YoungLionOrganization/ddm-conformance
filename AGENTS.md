# Contribution rules

## Current assignment and handoff

Read [RULES.md](RULES.md) and [GOAL.md](GOAL.md) before selecting work. For a file-driven `/goal`, use the named outcomes to limit roadmap selection. Follow explicit owner requests independently. An idle goal authorizes no backlog work.

Pin both the specification and tested implementation. Keep the oracle independent from the implementation under test.

On every resume compare remote main, your working revision and existing evidence. Record the next unmet check before yielding. Preserve the goal on failure or interruption. For a supporting goal, return results to its coordinator and keep the parent thread active. For a standalone goal, verify the reset on main before marking the Codex goal complete.


Before starting, inspect the Git history, working tree, source requirement and roadmap acceptance criterion. Review and verify directly related fixture, code, test and documentation changes together. Commit each meaningful step as soon as it is complete. Use short English Conventional Commits messages. Exclude temporary output and secrets.

Develop substantial changes on a separate branch. Record the relevant test and build results before opening a pull request. Respect branch protection and preserve the incremental history. Rewrite history only when explicitly requested or required by repository policy.

For a format change, link the specification decision and the affected conformance case. State the target profiles, layouts, versions and supporting evidence in the pull request. Record unresolved interpretation questions in the specification decision log. Keep candidate fixtures clearly marked until the governing rule is approved.

Review expected values independently of the implementation that produced the bytes. Preserve the inputs and expectations used by published reports. When either changes, identify the replacement revision and explain which previous results it affects.

## Mandatory targeted architecture context

Read the [shared preamble](ARCHITECTURE.md#L1-L41) once; select relevant [ROADMAP.md](ROADMAP.md) stable IDs and fetch only their linked architecture lines plus ancestors and applicable spec/fixture sections. Never load full architecture by default. Use [open decisions](docs/OPEN-DECISIONS.md) and exact pinned core/spec context. Candidate definition, independent approval, observed result and release claim are distinct. Section 16 ticks mean scenario definitions exist only. No check of an implementation or approval requirement without independent evidence. After architecture edits run `python3 tools/sync_roadmap_refs.py`; before commit run `python3 tools/sync_roadmap_refs.py --check`. Stable IDs survive line shifts; keep roadmap synchronized in the same commit. Preserve atomic Conventional Commits and never activate proposed types based on candidate design.

## Owner workflow · Atomic & Incremental Commits

These defaults apply to every personal and organization project unless the owner explicitly changes them. Keep repository-specific constraints in force. Inspect the tree, working changes, history, relevant policies and nearest instructions before editing. Preserve unrelated work. Break the task into observable increments with a check for each.

- Review the diff, run relevant checks and commit each meaningful increment promptly during development. Never save the entire task for a final batch. Prefer a single file when independent. Keep coupled changes together so each commit remains coherent, reviewable, traceable, reversible, testable and buildable. Never split just to increase the count.
- Separate features (`feat`), fixes (`fix`), architecture and restructuring (`refactor`), formatting and visual changes (`style`), optimization (`perf`), tests (`test`), documentation (`docs`), build and packaging (`build`), automation (`ci`), maintenance (`chore`) and reversions (`revert`) when independent. Isolate dependencies, cleanup, security, platform compatibility and newly discovered defects by purpose. Update tests and documentation alongside behavior.
- Use short, specific English Conventional Commits. Add a scope, explanation of why or breaking change notice where useful. Check staged files for unrelated edits, secrets, temporary files and unnecessary build output.
- Use a suitable branch for substantial changes. Respect permissions and branch protections. Before a PR review changes, build status and relevant test results. Preserve the incremental history in review. Avoid unnecessary squash. Rewrite history only on explicit request or when repository policy requires it.

## Working with the engineering plugins

Apply each practice within its scope. Follow the project's own release, compatibility and review rules even when a tool is unavailable.

- **GitHub** · Confirm owner, repository, branch and revision. Read applicable issues, reviews and checks. Link changes to requirement IDs and evidence. Separate local results from remote CI. Never infer permission to publish, merge or change protection from write access.
- **Superpowers** · Select relevant skills first. Clarify material design choices and acceptance criteria before substantial implementation. Plan small verifiable steps. Reproduce bugs and trace the cause before fixing. For behavior changes, run a failing test, make it pass, then refactor. Check review feedback against the source. Run fresh verification and read its output before claiming completion.
- **Ponytail** · Question speculative scope. Reuse local code, then standard library and native capabilities before adding dependencies or custom machinery. Choose the smallest maintainable change that meets the contract. Preserve error handling, security, accessibility and tests. Measure before optimizing.
- **No AI Slop** · Keep the author's voice, vocabulary, uncertainty and meaning. Make minimal edits. Replace generic claims, filler and canned contrasts with concrete behavior, paths and results. Never invent citations, numbers or endorsements. For detection alone, quote the pattern and suggest a fix without rewriting or guessing authorship.
- **Elephant-Goldfish Model** · As builder, capture goals, assumptions, decisions and evidence. As reviewer, check the artifact against requirements with fresh context, looking for counterexamples, omissions and drift. Resolve findings with evidence and repeat affected checks. Distinguish self-review from independent review. When a phased protocol is invoked, respect its explicit checkpoints and approval boundaries.

## Security and evidence

Use the YoungLion security review approach within authorized scope. Trace data across trust boundaries, check permissions, dependency provenance, logs and CI exposure. Use synthetic fixtures, redact sensitive data and report private findings privately. Separate verified impact from hypotheses. Record the affected path, conditions, minimal fix, regression check and remaining risk. Keep credentials and personal data out of examples.
