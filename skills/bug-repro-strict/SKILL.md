---
name: bug-repro-strict
description: Reproduce, diagnose, fix, and validate reported bugs, tracked defects, CI regressions, and testcase failures using the test owner's actual method. Distinguish final owner-method acceptance from focused or provisional evidence; scale review and project-wide tests to risk.
---

# Bug Repro Strict

## Final acceptance never changes silently

For a bug fix, reproduce and finally validate with the test owner's actual repository, script/controller, environment, topology, commands, parameters, case order, cleanup, matrix, and pass/fail criteria. Inspect the original artifacts and raw results; do not replace them with synthetic scripts, unit tests, manually reconstructed flows, or smaller matrices and call that equivalent. If the owner/user authorizes a testcase correction or narrower method, record the exact old/new test commits and difference before using it. Otherwise differences are provisional, not strict acceptance.

Never claim Fixed, create a closure-implying issue-tracker comment, or report a full owner-method PASS when the actual failing cell, full required matrix, candidate runtime identity, or original acceptance criteria are unproven. Preserve original failures and classify environment, product, and testcase problems separately. A PASS label is not sufficient if the testcase did not actually execute its named protocol, buffer mode, key set, or assertion.

## State transitions and economical feedback

1. Identify the original owner method, failure signature, candidate base, and relevant topology. Reproduce first when feasible; if access is blocked, state what is provisional and continue focused source/build/log work.
2. Before implementing, locate the existing owner/call path and separate design background from the actual missing behavior. For nontrivial changes use `implementation-scope-control` when available; do not introduce a second mechanism solely because the owner describes the system's whole flow. Implement the narrow fix; run affected builds and focused tests. Do not run the project-wide suite at every edit or review pass.
3. Review the stable cumulative base-to-candidate diff, including affected tests and surrounding invariants. Resolve findings, rerun affected tests, then decide whether a project-wide suite is required.
4. Freeze product source, test-owner source, and formal candidate artifact identities. Preflight testcase semantics and deployment before launching an expensive owner matrix. Run the owner's complete required method with clean independent validation and raw evidence. Submit the same reviewed/validated candidate to the CR/MR; do not create the CR for a bug fix before these gates.
5. On merge or explicit pause, close out the task-owned worktree safely. A mere CR creation or temporary blocker is not completion.

If a test fails after review, first classify it. Environment repair or redeployment with no code change does not invalidate review. A product/test change requires focused tests and review of its changed hunks plus affected invariants; rerun the affected verification and the full owner method on the final candidate. Re-review the entire cumulative risk domain only when architecture, public behavior, concurrency/lifetime invariants, or scope materially changes. Do not restart identical multi-agent reviews just because a machine failed or a test was rerun.

## Review gate

Every code change needs an independent review before merge; multiple reviewers and rounds are risk decisions, not a universal fixed count:

- Local, bounded changes: one independent reviewer and one pass.
- Cross-module or compatibility changes: a primary reviewer; add a domain reviewer when that domain is actually affected.
- Concurrency/lifetime, persistence/data loss, ABI or protocol compatibility, multi-node state, or upgrade/rollback: two or three independent reviewers with complementary focus, normally one pass.

A second full pass is for systemic P0/P1 findings requiring redesign, materially expanded scope, or an explicit project/user gate. Local P2 corrections need focused re-review, not automatic repetition of every role. For more than 300 added-plus-deleted production-code lines (exclude tests/docs/generated/vendor), add independent necessary-scope/reuse review; line count alone does not require further rounds. Resolve P0/P1/P2 or obtain explicit user acceptance; record why rejected findings are invalid. Reviewers may share the immutable diff and raw-evidence index, but must independently assess their assigned risks. Do not manufacture edits or repeat a no-finding review on an unchanged diff.

The final reviewed source, source of the formal candidate, and CR submission must identify the same candidate. If only owner testcase code changes, do not rebuild an unchanged product merely for its new test commit: review the changed testcase and rerun the full required owner method against the same product, recording both identities.

## Test scheduling and preflight

Project-wide unit/integration suites are distinct from the test owner's complete official bug testcase. Run changed-target build, relevant unit tests, and nearby integration tests during development. Run a project-wide suite once on the stable candidate only when requested, required by CI/release policy, or necessary because shared components/dependencies/configuration make the impact unbounded. An equivalent authoritative CI run for the exact candidate may replace a redundant local project-wide run, never the owner's distinct official method. When not required, record why focused coverage is sufficient.

Before an expensive official run, check without replacing the testcase: artifact and test commits, selected hosts and access, free disk/process limits, owner command/config, which real keys and API modes each cell exercises, and whether logging/process observers start before the first candidate process. If a cell is known to assert the wrong object or not select its claimed API mode, seek an owner-authorized correction before repeatedly running a false-green matrix. Avoid changing owner flags, order, cleanup, or case count to make preflight pass.

On project-suite failure, inspect the raw error and correct the cause; rerun focused failures first. Do not repeatedly run a known OOM/dependency-failing full build/test or rerun the whole suite until it happens to pass. Keep resource-bounded build retries distinct from any owner-script execution whose parameters must remain exact.

## Independent validation and deployment

The final owner-method verdict must come from a clean, independent agent that did not implement the fix. Give it only the owner work item/artifacts, candidate and QA identities, formal artifact, and access instructions, not the desired result or a replacement script. It must inspect raw exits, counts, actual failure signatures, cleanup, and relevant running process identities. If independent validation is unavailable, report the fix as provisional/blocked.

A full Docker image rebuild is not required solely to place a new binary on a compatible test machine. A versioned formal candidate binary, package, wheel, RPM, or fast install is acceptable when it comes from the frozen source and all relevant server/master, client, libraries, workload and Python processes are proven to execute/load the expected compatible artifacts. Do not use an untracked implementation build tree as independent acceptance. When image contents, runtime dependencies, entrypoint, or image packaging are the tested change, build/test that image.

For remote installation or multi-node tests, read [deployment and closeout checks](references/deployment-and-closeout.md) before deployment or worktree cleanup. Follow the project's own transfer policy and any stricter rule from the test owner. Do not weaken host verification or change authentication to make a transfer succeed. No transfer or cleanup is implied merely by invoking this skill.

## Evidence and status

Keep one authoritative current-status record for candidate/QA identity, blockers and the next gate; archive superseded snapshots instead of appending competing claims of what is "latest". Keep one raw-evidence index; reviewers can reuse the same immutable logs rather than generating duplicate collections. Report separately: source contains fix, focused tests pass, project-wide suite pass, partial owner matrix, and independent full owner-method pass. Unknown or mismatched candidate identity, an invalid testcase assertion, or missing required cell remains NOT STRICTLY VERIFIED. Never call an old candidate's PASS the final candidate's PASS.
