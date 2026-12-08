#!/usr/bin/env python3
"""Validate the entrypoints table in AGENTS.md or another file."""

import argparse
import re
import shlex
import shutil
import sys
from pathlib import Path

FENCE = re.compile(r"^\s*(```|~~~)\s*entrypoints\s*$")


def parse(text):
    rows, errors, in_block, fence = [], [], False, None
    for number, line in enumerate(text.splitlines(), 1):
        match = FENCE.match(line)
        if match and not in_block:
            in_block, fence = True, match.group(1)
            continue
        if in_block and line.strip().startswith(fence):
            in_block = False
            continue
        if not in_block:
            continue
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        parts = [part.strip() for part in stripped.split("|")]
        if len(parts) < 6:
            errors.append(
                f"line {number}: need 6 columns: task | command | cwd | target | precondition | diagnosis"
            )
            continue
        rows.append({
            "line": number,
            "task": parts[0],
            "command": parts[1],
            "cwd": parts[2],
            "target": parts[3] if len(parts) > 3 else "",
            "pre": parts[4] if len(parts) > 4 else "",
            "symptom": parts[5] if len(parts) > 5 else "",
        })
    if in_block:
        errors.append("unterminated entrypoints block")
    return rows, errors


def first_token(command):
    try:
        tokens = shlex.split(command)
    except ValueError:
        tokens = command.split()
    index = 0
    while index < len(tokens) and tokens[index] == "env":
        index += 1
        while index < len(tokens) and "=" in tokens[index]:
            name = tokens[index].split("=", 1)[0]
            if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name):
                break
            index += 1
    return tokens[index] if index < len(tokens) else ""



def tokens_after_executable(command):
    try:
        tokens = shlex.split(command)
    except ValueError:
        tokens = command.split()
    if tokens and tokens[0] == "env":
        index = 1
        while index < len(tokens) and "=" in tokens[index] and not tokens[index].startswith("-"):
            index += 1
        return tokens[index + 1:]
    return tokens[1:]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--file", default="AGENTS.md")
    parser.add_argument("--root", default=".")
    args = parser.parse_args()
    root = Path(args.root).expanduser().resolve()
    path = Path(args.file)
    if not path.is_absolute():
        path = root / path
    if not path.is_file():
        print(f"missing {path}", file=sys.stderr)
        return 2
    rows, errors = parse(path.read_text(encoding="utf-8"))
    if not rows and not errors:
        print(f"{path}: no entrypoints block", file=sys.stderr)
        return 1
    seen = {}
    for row in rows:
        task = row["task"]
        if task in seen:
            errors.append(f"{task}: duplicate task at line {row['line']}")
        seen[task] = row["line"]
        cwd = Path(row["cwd"])
        if not cwd.is_absolute():
            cwd = root / cwd
        if not cwd.is_dir():
            errors.append(f"{task}: working directory missing: {cwd}")
        if not row["target"]:
            errors.append(f"{task}: missing target column")
        token = first_token(row["command"])
        if not token:
            errors.append(f"{task}: empty command")
            continue
        if "/" in token:
            target = Path(token)
            if not target.is_absolute():
                target = cwd / target
            if not target.exists():
                errors.append(f"{task}: command target missing: {target}")
        elif shutil.which(token) is None:
            errors.append(f"{task}: executable not on PATH: {token}")
        for argument in tokens_after_executable(row["command"]):
            if argument.startswith("-") or not argument.endswith((".py", ".sh")):
                continue
            target = Path(argument)
            if not target.is_absolute():
                target = cwd / target
            if not target.exists():
                errors.append(f"{task}: script argument missing: {target}")
    for error in errors:
        print(error, file=sys.stderr)
    if errors:
        return 1
    print(f"entrypoints ok: {len(rows)} rows")
    return 0


if __name__ == "__main__":
    sys.exit(main())
