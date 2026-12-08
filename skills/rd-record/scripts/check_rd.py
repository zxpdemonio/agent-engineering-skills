#!/usr/bin/env python3
"""Check that rd/INDEX.md and topic records share one schema."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

FIELDS = [
    "status",
    "updated",
    "question",
    "baseline",
    "design",
    "tests",
    "evidence",
    "analysis",
    "conclusion",
    "not-covered",
]
CURRENT_REQUIRED = [
    "baseline",
    "design",
    "tests",
    "evidence",
    "analysis",
    "conclusion",
    "not-covered",
]
ID_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
DATE_RE = re.compile(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$")
MAX_VALUE = 240
INDEX_MARK = "不要打开 rd/archive"
INDEX_TEXT = """# rd

先读本文件。继续该题目或写报告时，只打开对应的一条 current 或 exploring。不要打开 rd/archive，除非任务是追查被替换的结论。

| id | status | conclusion | record |
| --- | --- | --- | --- |
"""


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    check = sub.add_parser("check")
    check.add_argument("root")
    init = sub.add_parser("init")
    init.add_argument("root")
    args = parser.parse_args(argv)
    root = Path(args.root).expanduser().resolve()
    if args.cmd == "init":
        return init_index(root)
    errors = check_root(root)
    if errors:
        for err in errors:
            print(err, file=sys.stderr)
        return 1
    print("rd record ok")
    return 0


def init_index(root: Path) -> int:
    index = root / "rd" / "INDEX.md"
    if index.exists():
        print(f"index already exists: {index}", file=sys.stderr)
        return 1
    index.parent.mkdir(parents=True, exist_ok=True)
    index.write_text(INDEX_TEXT, encoding="utf-8")
    print(f"created {index}")
    return 0


def check_root(root: Path) -> list[str]:
    index = root / "rd" / "INDEX.md"
    if not index.is_file():
        return [f"missing {index}"]
    text = index.read_text(encoding="utf-8")
    errors = []
    if INDEX_MARK not in text:
        errors.append("rd/INDEX.md: missing archive read boundary")
    rows, table_errors = parse_index(text)
    errors.extend(table_errors)
    seen = set()
    questions = {}
    for row in rows:
        ident = row["id"]
        if ident in seen:
            errors.append(f"rd/INDEX.md: duplicate id {ident}")
        seen.add(ident)
        if not ID_RE.fullmatch(ident):
            errors.append(f"rd/INDEX.md: bad id {ident}")
        if row["status"] not in {"exploring", "current", "superseded"}:
            errors.append(f"{ident}: bad status {row['status']}")
        if "|" in row["conclusion"]:
            errors.append(f"{ident}: conclusion contains a table separator")
        expected = (
            f"rd/archive/{ident}.md"
            if row["status"] == "superseded"
            else f"rd/{ident}.md"
        )
        if row["record"] != expected:
            errors.append(f"{ident}: record path must be {expected}")
            continue
        path = root / row["record"]
        if not path.is_file():
            errors.append(f"{ident}: missing {row['record']}")
            continue
        if row["status"] == "superseded":
            errors.extend(check_archive(ident, path, row["conclusion"]))
            continue
        errors.extend(check_record(ident, path, row))
        question = row.get("question", "")
        if question and question != "待定":
            questions.setdefault(question, []).append(ident)
    for question, ids in questions.items():
        if len(ids) > 1:
            errors.append("duplicate question: " + ", ".join(ids))
    return errors


def parse_index(text: str) -> tuple[list[dict[str, str]], list[str]]:
    lines = [line.strip() for line in text.splitlines()]
    header = "| id | status | conclusion | record |"
    try:
        start = lines.index(header)
    except ValueError:
        return [], ["rd/INDEX.md: missing id/status/conclusion/record table"]
    if start + 1 >= len(lines) or lines[start + 1] != "| --- | --- | --- | --- |":
        return [], ["rd/INDEX.md: missing table separator"]
    rows = []
    errors = []
    for line in lines[start + 2 :]:
        if not line:
            continue
        if not line.startswith("|"):
            errors.append("rd/INDEX.md: unexpected trailing line: " + line)
            continue
        cells = [cell.strip() for cell in line.strip("|").split("|")]
        if len(cells) != 4:
            errors.append("rd/INDEX.md: row must have 4 cells: " + line)
            continue
        rows.append(
            {
                "id": cells[0],
                "status": cells[1],
                "conclusion": cells[2],
                "record": cells[3],
            }
        )
    return rows, errors


def check_record(ident: str, path: Path, row: dict[str, str]) -> list[str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    errors = []
    if not lines or lines[0] != "# " + ident:
        errors.append(path.name + ": first line must be '# " + ident + "'")
        return errors
    body = lines[1:]
    if body and body[0] == "":
        body = body[1:]
    if body and body[-1] == "":
        body = body[:-1]
    if len(body) != len(FIELDS):
        errors.append(ident + ": expected " + str(len(FIELDS)) + " fields, found " + str(len(body)))
        return errors
    values = {}
    for field, line in zip(FIELDS, body):
        prefix = field + ": "
        if not line.startswith(prefix):
            errors.append(ident + ": expected field " + field)
            continue
        value = line[len(prefix) :]
        if not value or len(value) > MAX_VALUE or "|" in value:
            errors.append(ident + ": invalid " + field)
            continue
        values[field] = value
    if values.get("status") != row["status"]:
        errors.append(ident + ": status does not match index")
    if not DATE_RE.fullmatch(values.get("updated", "")):
        errors.append(ident + ": updated must be YYYY-MM-DD")
    if values.get("conclusion") != row["conclusion"]:
        errors.append(ident + ": conclusion does not match index")
    if "question" in values:
        row["question"] = values["question"]
    if row["status"] == "current":
        for field in CURRENT_REQUIRED:
            if values.get(field) == "待定":
                errors.append(ident + ": current record cannot leave " + field + " unknown")
    return errors


def check_archive(ident: str, path: Path, conclusion: str) -> list[str]:
    lines = [line for line in path.read_text(encoding="utf-8").splitlines() if line]
    if not lines:
        return [ident + ": empty archive"]
    errors = []
    for line in lines:
        parts = line.split(" | ")
        if len(parts) != 3 or not DATE_RE.fullmatch(parts[0]) or not parts[1] or not parts[2]:
            errors.append(ident + ": bad archive line")
    last = lines[-1].split(" | ")
    if len(last) == 3 and last[1] != conclusion:
        errors.append(ident + ": index conclusion does not match last archive line")
    return errors


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
