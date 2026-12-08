# Deployment and worktree closeout checks

Use this reference only when transferring or installing candidate artifacts, observing owner tests, or deleting task worktrees. Project-specific paths, scripts, and topology come from the user/test owner; these checks never authorize new machines, credentials, or testcase modifications.

## One candidate, all roles and nodes

Create one immutable manifest with product source commit/patch, build flags, formal artifact hashes, owner-test repository and commit, and expected node/role mapping. Record distinct expected hashes and compatibility for master/server, client/SDK, native libraries, Python wheel/extension, and original testcase workload/driver. Different role hashes are normal; unapproved mixed product versions are not. Retaining the owner's test workload can be correct when its ABI with the candidate SDK is verified.

Inspect package contents and relevant ELF Build IDs, SONAME, DT_NEEDED, RPATH/RUNPATH and target runtime dependencies. Packaging may strip or omit files unexpectedly, and an installed RPM/image tag is not proof that every needed role was updated. Keep an identified previous-version state for safe recovery.

Stage the same formal candidate on every designated node, check file hashes and dependencies everywhere, then use the owner's existing controller/startup path for coordinated activation. If one node or role differs, do not start the next full test round. An approved mixed-version rolling test needs its own explicit compatibility criteria. A corrected candidate requires a new manifest; old test results do not transfer.

Before the first official cell, confirm the effective launcher, command, symlink target, working directory, PATH, LD_LIBRARY_PATH/LD_PRELOAD, container/mount/PID namespace, Python interpreter/venv/shebang, PYTHONPATH/sys.path and candidate module origins. A probe in another Python environment, `which`, package version, image tag, and hashes of newly installed files are supporting evidence only. Do not change the owner's original script to force a different interpreter or mode.

Start read-only process observation before owner-run product processes appear. For each relevant server/master, client, workload and Python child, bind PID plus start time and namespace to `/proc/<pid>/exe`, actual SHA/Build ID, `/proc/<pid>/maps` for native libraries/extensions, and when relevant device/inode. A `(deleted)` mapping or previous library means the running process is stale even if disk has a new file. After every restart/controller rebuild, recheck new processes. Record module-origin evidence for pure Python imports under the actual launch environment; if true process identity remains unknown, do not promote the run to strict PASS. Produce one per-node/role PASS/BLOCKED receipt that independent reviewers can audit without repeating manual checks. Do not replace the owner testcase with this observer.

## Transfer scope

Follow the project's own transfer policy and any stricter rule from the test owner. Do not weaken host verification or change authentication to make a transfer work. If the owner's original deployment script conflicts with a stricter applicable rule, report the conflict and seek an owner-accepted equivalent rather than silently altering the official method. Record the actual executing host, source and destination, exit status, and matching hashes at both ends. File delivery is not running-process attestation.

## Closeout and disk pressure

Once the PR is actually merged or the work item is explicitly paused, close out that task's worktree in the same wrap-up. Identify the exact worktree with `git worktree list`; never remove a main worktree, another task's directory, or a directory still used by an active test, process, or person. Inventory tracked, staged, unstaged, untracked, and ignored files, including logs, cores, raw QA evidence and user data. Preserve needed changes and a restartable branch/patch/untracked-file checkpoint; verify the archive/target before deletion. Do not treat a Git commit as containing ignored files.

Remove known regenerable caches after checking their exact targets. Prefer normal `git worktree remove` and retain branches by default. A dirty paused worktree may be force-removed only after *all* needed content has a verified recoverable copy, exact target ownership is clear, and no process depends on it; never force-remove unknown contents. If those conditions are not met, report the exact worktree, reason and recovery condition as cleanup deferred rather than calling it deleted. Do not silently kill tests or erase raw evidence to save disk.
