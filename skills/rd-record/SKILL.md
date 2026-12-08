---
name: rd-record
description: 研发中的探索、设计、测试、测试数据和分析要按同一规范写入项目检出里的 rd 记录，并按同一规范读取。其他 agent 先读 rd/INDEX.md，只打开当前这条记录。写报告、交接或继续该题目时用它，避免漏掉最终结论，也避免把过期探索整份读进上下文。不负责对外篇章和基线口径。某个项目 skill 已指定唯一验收文件时，不另写一套状态。
---

# 研发记录的读写规范

写和读用同一份字段。会话、skill 文件和聊天目录都不是记录。每个项目只有这三处：

- `rd/INDEX.md`：每个题目一行，用来发现当前结论。
- `rd/<id>.md`：这个题目现在的字段。
- `rd/archive/<id>.md`：被替换的旧结论，一行一条。

记录放在代码和证据所在的检出根目录。项目 skill 指定了检出目录时用那个目录。不要写到当前聊天目录，也不要把研发结论写进 skill；skill 里的旧手记会在每次加载时占上下文，并且会过期。公开仓库不要写入内部地址、工单号和未公开数据，这种记录放在项目 skill 指定的内部检出。

某个项目 skill 已经指定唯一验收文件时，验收以那个文件为准。rd 的 conclusion 必须和它一致，evidence 指向该文件，不平行维护第二套状态。

id 用小写英文和连字符，题目不变就不改 id，不要把日期编进 id。

## 写

先读 `rd/INDEX.md`。同一题目更新原来的 id，不新建平行记录。

当前记录只有这些字段，顺序固定，每个字段一行。值里不要包含 `|`。还不知道就写 `待定`，不要省略字段，也不要另加段落。

`status`、`updated`、`question`、`baseline`、`design`、`tests`、`evidence`、`analysis`、`conclusion`、`not-covered`。

- `status` 只能是 `exploring` 或 `current`。`current` 表示后续报告可以引用，此时除 `updated` 外都不能是 `待定`。
- `updated` 是 `YYYY-MM-DD`。
- `conclusion` 是一句可以引用的话。索引里的 conclusion 必须和它逐字相同。
- `evidence` 写结果、条件和原始数据路径，不粘贴日志、剖面或测试输出。
- 原始文件留在原地。记录只保存能复用的结论和路径。

结论、设计或证据被替换时，先往 `rd/archive/<id>.md` 追加一行：`YYYY-MM-DD | 旧 conclusion | 为什么不再是当前结论`。再改当前记录和索引。题目放弃时，索引改为 `superseded`，record 改为 `rd/archive/<id>.md`，删除 `rd/<id>.md`。

写完后运行：

`python3 ~/.codex/skills/rd-record/scripts/check_rd.py check <检出根>`

检查失败就改记录。不要靠记忆继续写报告。`init` 只在没有索引时建立空的 `rd/INDEX.md`。

## 读

读到够用就停。

0. 只读 `rd/INDEX.md`。查找题目或只要当前结论时，到这里就停。
1. 只打开索引选中的那一份 `rd/<id>.md`。写报告、接手或继续设计，需要基线、设计、测试、证据和分析时，读这一级。
2. 只有核对、画图或质疑某个数字时，才打开 `evidence` 里的路径。

不要打开 `rd/archive`，除非任务就是追查被替换的旧结论。不要把 superseded 行写进报告。没有 `rd/INDEX.md` 时，不要从聊天或旧 handoff 拼结论；正在做这项研发，就按本规范建记录。

## 和报告的关系

写设计文档、总结、测试报告、PR 或缺陷评论前，先按上面的级别读取。报告里的结论、基线和数字必须来自记录的对应字段。会话里有更新的结果时，先写回记录并让检查通过，再从记录写报告。篇章用 `reader-facing-doc`，对外取舍用 `baseline-outcome-writing`。

## 形状

索引：

| id | status | conclusion | record |
| --- | --- | --- | --- |
| parse-cache | current | 相同输入命中缓存时跳过重复解析，同条件由 120ms 变为 35ms | rd/parse-cache.md |

当前记录：

# parse-cache

status: current
updated: 2026-12-04
question: 重复解析同一批输入还能省多少时间
baseline: main abc123，1 万条固定输入，单进程，120ms
design: 输入指纹未变时复用上次解析结果。解析语义和错误码不变。
tests: 同机，abc123 与改动后各跑这 1 万条。bench/parse.sh
evidence: 改动后 35ms，解析函数从这条路径的 profile 中消失。logs/parse-20261204.txt
analysis: profile 里解析占这条路径 40%，不是端到端占比，不能直接换成整体时延差。
conclusion: 相同输入命中缓存时跳过重复解析，同条件由 120ms 变为 35ms
not-covered: 多进程；输入分布变化后的命中率
