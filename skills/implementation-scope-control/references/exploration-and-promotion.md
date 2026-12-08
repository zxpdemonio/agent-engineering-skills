# Exploration and promotion

Read this only for open-ended optimization, architectural alternatives, or when an implementation turns into a sequence of experiments. An exploratory candidate is not a submission candidate.

## Experiment lane

- Record the current baseline and one testable hypothesis: expected effect, primary correctness/performance measure, original workload or entrypoint, controlled environment, and stopping condition. One variable per comparison is preferred when it permits causal attribution; if interactions require several variables, explicitly identify them instead of pretending they are one.
- Keep experimental versions in identifiable commits/patches or a separate, safely managed worktree. Keep temporary instrumentation, failed attempts, and alternative implementations out of the production candidate. A feature flag is not a substitute for removing unneeded experiment code: hidden code still adds maintenance and review scope.
- Screen cheaply with relevant builds and targeted checks. For noisy performance results, compare baseline and candidate under matched conditions with repeated, paired or interleaved runs; do not generalize from a single microbenchmark to end-to-end performance. A failure of correctness, unsupported complexity cost, or benefit indistinguishable from noise is a stop/rethink signal, not an instruction to add a second compensating subsystem.
- Preserve compact evidence: hypothesis, base/candidate identity, actual commands/configuration/environment, measurements and conclusion. Keep discarded results for learning, not in the final diff. Do not repeat unrelated full review, full project tests, packaging or deployment for every tentative version.

## Promotion gate

1. Choose the result only when it meets the stated correctness and target-workload criteria; otherwise report the learning and stop or revise the hypothesis. Official test-owner methods, when applicable, remain unchanged.
2. Return to the stable production base and reconstruct the delta map from current source. Extract only supported hunks; cherry-pick an isolated commit when genuinely clean, otherwise implement the proven idea at the existing integration point. Do not merge the entire experiment branch by default.
3. Remove trial-only instrumentation, stale branches/flags, alternate paths, and unused abstractions. Make the final cumulative diff readable against the design; identify any proposed behavior outside it before proceeding.
4. Run proportionate focused verification, then the normal risk-based review, required project suite, formal artifact and official validation gates for the selected production candidate. An experiment's partial PASS does not transfer to a different final candidate.

On merge or explicit pause, hand off recoverable experiment evidence and safely close out task-owned worktrees according to the applicable worktree policy; never delete an active or unpreserved worktree merely to tidy up.
