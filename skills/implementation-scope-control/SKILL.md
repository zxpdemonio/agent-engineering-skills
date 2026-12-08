---
name: implementation-scope-control
description: Use when implementing features or behavior changes in an existing codebase from whole-system designs, or promoting exploratory code. Locate the canonical implementation and define only the missing delta before editing; avoid duplicate and out-of-scope code. Not for read-only discussion or trivial text-only edits.
---

# Implementation Scope Control

Treat a design's description of the system as context, not a list of things to implement. The user's desired behavior defines the target; the checked-out source and its actual call paths establish the current state. A design's claim that something already exists is a search lead, not proof; a description of existing behavior is not authorization to rewrite it.

## Before production edits: establish the delta

1. Identify the requested observable change, its acceptance evidence, relevant non-goals, and the comparison base. For exploratory work, a hypothesis and measurable decision criterion replace a fixed implementation design; use [exploration and promotion](references/exploration-and-promotion.md).
2. Locate only the relevant current implementation. Search by behavior and domain terms as well as names; inspect definitions, production callers, ownership/state transitions, configuration/registration, and adjacent tests. A matching name is not proof of matching semantics; one failed text search is not proof of absence. Respect repository-specific instructions and any user's stated boundaries.
3. Make a compact **delta map** for material flows: `existing—reuse`, `existing—modify`, `absent—add`, or `unverified`. For each decision, point to a source path/symbol or a bounded search result, and state the specific difference between current behavior and requested behavior. Mark narrated background and non-goals as `leave unchanged`. Keep the map proportional to the task; do not inventory the whole repository or require the user to label every design sentence.
4. State the smallest viable edit surface: existing integration point, affected callers/tests, and any genuinely new concept. Share a short map before significant edits when it would let the user catch a mistaken interpretation; proceed without waiting when the boundary is clear. If a *material* change depends on an unverified architectural assumption or a conflict between the design and actual code, stop that part and ask one focused question. Continue safe, independent work.

Do not create a helper, state machine, owner, scheduler, protocol/API, or replacement implementation solely because the design mentions that behavior. Reuse the canonical path when its contract matches. If it does not match, explain the concrete mismatch before extending it or introducing a separate path. Do not force reuse across different contracts just because code looks similar.

## While implementing

- Tie each new production concept to an agreed delta, actual production caller, and acceptance value. Preserve the current owner and invariants unless the requested change requires their replacement; no speculative future-proofing, second source of truth, or test-only public production API.
- When a failed attempt or review finding tempts a broader mechanism, compare again with the original base and delta map. Revise the map first if a newly discovered fact changes the required scope. Separate optional improvements for user choice rather than folding them into the candidate.
- At a stable candidate, examine the cumulative base-to-candidate diff against the map: which hunks implement the delta, which are necessary support, and which are exploratory or design-external residue? Remove unsupported code without deleting necessary compatibility or safety behavior. Code size is an investigation signal, not a universal cap.

## Modes and boundaries

For uncertain approaches, performance tuning, or competing designs, use [exploration and promotion](references/exploration-and-promotion.md) before adding experiment code to a production candidate. The same delta map applies again when promoting results.

This skill controls *what to change*, not the test owner's acceptance criteria, security/permission policy, or independent pre-merge review. Follow applicable bug-validation and code-review skills for those later gates. Do not run full suites, formal packaging, or repeated heavy review merely to decide whether an experimental idea is worth keeping. Do not delete a user's worktree or evidence just because an experiment was discarded; perform the normal safe closeout only when the work item is merged or explicitly paused.
