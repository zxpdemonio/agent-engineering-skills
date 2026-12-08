#!/usr/bin/env python3
"""Report reproducible Git code-size metrics without mixing diff scopes."""

from __future__ import annotations

import argparse
import pathlib
import subprocess
import sys
from collections.abc import Iterable


def run(repo: pathlib.Path, *args: str) -> str:
    result = subprocess.run(
        ["git", "-C", str(repo), *args],
        check=True,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    return result.stdout.strip()


def run_bytes(repo: pathlib.Path, *args: str) -> bytes:
    return subprocess.check_output(["git", "-C", str(repo), *args])


def parse_numstat(output: str) -> tuple[int, int, int, int]:
    added = deleted = files = binary = 0
    for line in output.splitlines():
        fields = line.split("\t")
        if len(fields) < 3:
            continue
        files += 1
        if fields[0] == "-" or fields[1] == "-":
            binary += 1
            continue
        added += int(fields[0])
        deleted += int(fields[1])
    return files, binary, added, deleted


def numstat(repo: pathlib.Path, left: str, right: str, paths: list[str]) -> tuple[int, int, int, int]:
    command = ["diff", "--find-renames", "--numstat", left, right]
    if paths:
        command += ["--", *paths]
    output = run(repo, *command)
    return parse_numstat(output)


def working_tree_numstat(
    repo: pathlib.Path, staged: bool, paths: list[str]
) -> tuple[int, int, int, int]:
    command = ["diff", "--find-renames", "--numstat"]
    if staged:
        command.append("--cached")
    else:
        command.append("HEAD")
    if paths:
        command += ["--", *paths]
    output = run(repo, *command)
    return parse_numstat(output)


def tracked_files(repo: pathlib.Path, ref: str, paths: list[str]) -> Iterable[str]:
    command = ["ls-tree", "-r", "--name-only", "-z", ref]
    if paths:
        command += ["--", *paths]
    output = run(repo, *command)
    excluded = {"target", "vendor", ".git", "node_modules", "dist", "build", "tmp"}
    for name in output.split("\0"):
        if not name:
            continue
        path = pathlib.Path(name)
        if any(part in excluded or part.startswith(".tmp") for part in path.parts):
            continue
        yield name


def line_count(data: bytes) -> tuple[int, bool]:
    if b"\0" in data:
        return 0, True
    # Count logical lines, including a final unterminated line.
    return data.count(b"\n") + bool(data and not data.endswith(b"\n")), False


def loc(repo: pathlib.Path, ref: str, paths: list[str], extensions: list[str]) -> tuple[int, int, int]:
    files = binary = lines = 0
    normalized = {ext if ext.startswith(".") else f".{ext}" for ext in extensions}
    for name in tracked_files(repo, ref, paths):
        path = pathlib.Path(name)
        if normalized and path.suffix not in normalized:
            continue
        files += 1
        count, is_binary = line_count(run_bytes(repo, "cat-file", "blob", f"{ref}:{name}"))
        if is_binary:
            binary += 1
        else:
            lines += count
    return files, binary, lines


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", default=".", help="Git worktree (default: .)")
    parser.add_argument(
        "--mode",
        choices=("branch", "range", "worktree", "staged", "loc"),
        default="branch",
        help="Metric to report (default: branch)",
    )
    parser.add_argument("--base", default="origin/main", help="Reference used to find merge-base")
    parser.add_argument("--head", default="HEAD", help="Commit to measure")
    parser.add_argument("--before", help="Left ref for --mode range")
    parser.add_argument("--after", default="HEAD", help="Right ref for --mode range")
    parser.add_argument(
        "--ext",
        action="append",
        default=[],
        help="Extension filter for --mode loc (repeatable, e.g. --ext rs)",
    )
    parser.add_argument("--path", action="append", default=[], help="Optional pathspec; repeatable")
    args = parser.parse_args()

    repo = pathlib.Path(args.repo).resolve()
    try:
        if args.mode == "loc":
            head = run(repo, "rev-parse", "--verify", args.head)
            files, binary, lines = loc(repo, head, args.path, args.ext)
            print(f"repo: {repo}")
            print(f"head: {head}")
            print(f"scope: {'all tracked paths' if not args.path else ', '.join(args.path)}")
            print(f"loc-files={files}, binary-files={binary}, total-loc={lines}")
            print("method: git ls-tree + git cat-file at HEAD (excluded target/vendor/.git/tmp*)")
            return 0

        if args.mode == "worktree":
            files, binary, added, deleted = working_tree_numstat(repo, staged=False, paths=args.path)
            print(f"repo: {repo}")
            print(f"head: {run(repo, 'rev-parse', '--verify', args.head)}")
            print(f"scope: {'all paths' if not args.path else ', '.join(args.path)}")
            print(f"worktree files={files}, binary-files={binary}, added={added}, deleted={deleted}, net={added - deleted}")
            print("method: git diff --find-renames --numstat HEAD (untracked files excluded)")
            return 0

        if args.mode == "staged":
            files, binary, added, deleted = working_tree_numstat(repo, staged=True, paths=args.path)
            print(f"repo: {repo}")
            print(f"head: {run(repo, 'rev-parse', '--verify', args.head)}")
            print(f"scope: {'all paths' if not args.path else ', '.join(args.path)}")
            print(f"staged files={files}, binary-files={binary}, added={added}, deleted={deleted}, net={added - deleted}")
            print("method: git diff --cached --find-renames --numstat (untracked files excluded)")
            return 0

        head = run(repo, "rev-parse", "--verify", args.head)
        if args.mode == "range":
            if not args.before:
                parser.error("--mode range requires --before")
            before = run(repo, "rev-parse", "--verify", args.before)
            after = run(repo, "rev-parse", "--verify", args.after)
            files, binary, added, deleted = numstat(repo, before, after, args.path)
            print(f"repo: {repo}")
            print(f"before: {before} ({args.before})")
            print(f"after: {after} ({args.after})")
            print(f"scope: {'all tracked paths' if not args.path else ', '.join(args.path)}")
            print(f"range files={files}, binary-files={binary}, added={added}, deleted={deleted}, net={added - deleted}")
            print("method: git diff --find-renames --numstat BEFORE AFTER")
            return 0

        base_ref = run(repo, "rev-parse", "--verify", args.base)
        merge_base = run(repo, "merge-base", head, base_ref)
        ahead = run(repo, "rev-list", "--count", f"{base_ref}..{head}")
        behind = run(repo, "rev-list", "--count", f"{head}..{base_ref}")
        files, binary, added, deleted = numstat(repo, merge_base, head, args.path)
    except subprocess.CalledProcessError as error:
        print(error.output, file=sys.stderr)
        return error.returncode or 1

    scope = "all tracked paths" if not args.path else ", ".join(args.path)
    print(f"repo: {repo}")
    print(f"head: {head}")
    print(f"base-ref: {base_ref} ({args.base})")
    print(f"merge-base: {merge_base}")
    print(f"base-ref divergence: ahead={ahead}, behind={behind}")
    print(f"scope: {scope}")
    print(f"branch-only files={files}, binary-files={binary}, added={added}, deleted={deleted}, net={added - deleted}")
    print("method: git diff --find-renames --numstat MERGE_BASE HEAD")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
