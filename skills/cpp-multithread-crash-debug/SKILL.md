---
name: cpp-multithread-crash-debug
description: Use when diagnosing C or C++ crashes, segfaults, memory corruption, data races, io_uring completion bugs, core dumps, flaky multithreaded tests, or crash-only performance regressions. Apply when Codex needs to debug native code with GDB, ASan/TSan/UBSan, thread backtraces, watchpoints, deterministic repro matrices, or when a suspected cache/lifetime/concurrency bug must be fixed rather than bypassed.
---

# C++ Multithread Crash Debug

## Operating Rule

Fix the failing invariant, not only the symptom. Do not disable a feature, bypass a cache, lower concurrency, or change timing as the final fix unless the user explicitly chooses that behavior. Treat those changes as diagnostics unless they repair the underlying contract.

## Debug Workflow

1. Reproduce on a clean state.
   - Remove old persisted state, cache files, device keys, and previous core dumps when the test domain requires isolation.
   - Record the exact binary, commit, device/input shape, environment variables, object count, value size, batch size, queue depth, and concurrency.
   - Run enough rounds to distinguish a deterministic fix from a timing accident.

2. Capture hard evidence before editing.
   - Enable core dumps when safe for the environment.
   - Collect `dmesg` or system logs around the crash timestamp.
   - In GDB, inspect `info threads`, `thread apply all bt full`, registers, signal frame, and the faulting address mapping with `info proc mappings` or `/proc/<pid>/maps`.
   - If the instruction pointer, return address, or stack is in heap/payload memory, treat it as memory corruption until proven otherwise.

3. Classify the crash.
   - Use-after-free or lifetime: look for async operations holding pointers to stack objects, moved vectors, catalog/cache entries, buffers, callbacks, SQE/CQE user data, or executor-local request state.
   - Out-of-bounds: check chunk offsets, payload sizes, transfer alignment, block units, checksums, and scatter/gather lengths.
   - Race: check shared catalog/cache maps, executor queues, completion rings, thread pool callbacks, and shutdown paths.
   - Crash-consistency: check temp-file replace, fsync, rename, partial manifest/catalog parsing, and rebuild fallback.

4. Add instrumentation that can stay or be removed cleanly.
   - Prefer assertions that document invariants over noisy logs.
   - Use ASan/UBSan for memory corruption and TSan for races when the workload can be reduced enough to run under sanitizer overhead.
   - Use GDB watchpoints only after narrowing to a specific object or address.

5. Fix at the ownership boundary.
   - Keep async request state alive until completion, then release it exactly once.
   - Validate cached metadata against the durable/root source before trusting it when the cache can change ordering or skip a consistency boundary.
   - Keep executor-specific behavior inside the executor and storage/cache semantics inside the backend.
   - Remove diagnostic branches, forced sleeps, hidden feature disables, and test-only knobs before finalizing.

6. Validate the real fix.
   - Run unit tests that cover the modified invariant.
   - Run the original crash reproducer repeatedly with cleanup before every round.
   - Run at least one control case that previously passed to ensure no regression.
   - Only then resume performance work.

## GDB Checklist

Use batch mode when possible:

```bash
gdb -q -batch \
  -ex "set pagination off" \
  -ex "thread apply all bt full" \
  -ex "info registers" \
  -ex "info files" \
  -ex "info proc mappings" \
  /path/to/binary /path/to/core
```

For live processes, attach only long enough to capture evidence, then detach. For multithreaded crashes, always inspect all threads, not only the crashing thread.

## Sanitizer Checklist

Use ASan/UBSan first for segfaults and corrupted stacks. Use TSan for suspected races after reducing the workload. Disable custom allocators only if they hide sanitizer reports, and record that the sanitizer run differs from the production binary.

## Final Answer Standard

Report:
- whether the crash is fixed;
- the root cause and the invariant repaired;
- the exact tests and cleanup performed;
- remaining risk, if any;
- performance only after stability is proven.
