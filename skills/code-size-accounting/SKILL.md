---
name: code-size-accounting
description: 统计代码量时明确基线、范围和口径，区分当前改动、提交增量、分支累计增量与功能子集，避免把分支历史或另一侧分支改动误报为功能代码量。
---

# Code Size Accounting

使用本 skill 回答“代码多少行”“本次增量多少”“功能增加了多少代码”等问题。任何数字都必须同时说明：仓库、HEAD、基线、路径范围、是否包含测试/文档/生成文件，以及 added/deleted/net 或 total LOC 的定义。优先运行 `scripts/count_code.py`，不要凭目录大小或未经说明的 `git diff` 估算。

## 统计口径

优先使用 `scripts/count_code.py`，它输出可复核的引用、merge-base（分支模式）、路径范围、文件数和 added/deleted/net 或 total LOC。需要手工核对时使用下面的等价命令。

- 当前未提交改动：`git diff --numstat HEAD`；暂存区另用 `git diff --cached --numstat`。这不是分支累计增量。
- 某个提交或提交区间：`git diff --numstat BEFORE AFTER -- <paths>`。这是该区间的文本增删。
- 分支相对基线的累计增量：先算 `BASE=$(git merge-base HEAD BASE_REF)`，再运行 `git diff --numstat "$BASE" HEAD -- <paths>`。禁止在基线分支落后或分叉时直接把 `git diff BASE_REF` 当作 branch-only 增量，因为它会混入基线分支另一侧的改动。
- 当前文件总行数：只对 `git ls-files` 返回的源码文件运行 `wc -l`；排除 `target/`、构建产物、vendor、临时目录和二进制文件。总行数不能与 diff added/net 混称。

脚本模式对应关系：默认 `--mode branch` 统计 merge-base 到 head；`--mode range --before X --after Y` 统计精确提交区间；`--mode worktree` 统计 HEAD 到当前工作树（含暂存和未暂存）；`--mode staged` 只统计暂存区；`--mode loc` 统计当前 HEAD 中匹配路径/扩展名的文本文件总 LOC。工作树模式不包含未跟踪文件，除非另行列出并明确说明。

`added` 和 `deleted` 来自 Git 的文本 diff；`net = added - deleted`。二进制文件的 numstat 可能是 `-`，必须单独列出，不能当成 0。重命名默认使用 `--find-renames` 并说明口径。

## 范围规则

先列出范围，再统计：

1. **全分支累计**：用于回答分支整体大小，通常会很大，不得称为“本次功能增量”。
2. **功能文件子集**：只包含实现和对应测试；文档、handoff、脚本单独列出，除非用户明确要求纳入。
3. **当前提交/工作树**：只回答最近变更，不追溯历史提交。

对跨层改动，至少拆成直接实现、复用的已有子系统、测试、文档四组；同时报告“直接实现文件”和“所有受影响文件”，避免把复用基础设施的历史代码算成新功能代码。

## 必须避免的错误

- 不要只报一个没有基线和路径范围的数字。
- 不要把 `git diff origin/main` 在 `behind > 0` 的分支上称为当前分支增量。
- 不要把仓库全量 LOC、分支累计 diff、单次提交 diff 混为“新增代码”。
- 不要为了让数字变小而静默排除测试；排除时必须明示。
- 不要把格式化造成的整文件重写、文档和 handoff 更新隐藏在功能代码量里。

## 输出格式

先给结论，再给一张简表：

| 指标 | 基线/范围 | added | deleted | net 或 total LOC |
| --- | --- | ---: | ---: | ---: |

随后给出实际命令、HEAD/base commit、排除项和必要的“为什么不同于之前数字”的解释。若用户只问一个数字，也必须附一句最小口径说明。
