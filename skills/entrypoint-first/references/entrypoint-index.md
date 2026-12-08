# 入口表格式

放在 AGENTS.md 或 README 顶部，一个 fenced 块，开头写 entrypoints。围栏用三个波浪号或三个反引号都行。

~~~entrypoints
# 任务 | 命令 | 工作目录 | 验证对象 | 前置条件 | 症状与诊断
test | /repo/.venv/bin/python -m pytest -q tests | . | 单元测试全量 | 依赖已装 | ModuleNotFoundError 改用项目 venv
lint | /repo/.venv/bin/ruff check src | . | 静态检查 | 无 | 全仓历史告警用文件列表
train-smoke | /repo/.venv/bin/python tools/train.py --smoke | . | 训练入口，单步 | data/sample 存在 | OOM 先跑 smoke
eval-variant | /repo/.venv/bin/python tools/eval.py --check --variant b | . | 指定变体 b 的执行路径 | 变体 b 已构建 | 启动日志里的变体与本列不符时停
~~~

## 字段

- 任务：短名，全仓唯一。
- 命令：可复制的完整命令，含解释器绝对路径。
- 工作目录：相对仓库根，或绝对路径。
- 验证对象：这条命令实际验证的实现、后端、模型或版本。写具体名字，不写“主流程”。
- 前置条件：跑之前必须成立的一条事实，能自动检查就自动检查。
- 症状与诊断：常见失败现象对应怎么改。这一列是给下一个 agent 看的。

## 规则

- 一行一个任务，不合并。
- 命令里不写未登记的中间脚本。
- 验证对象必须能在运行时的日志或参数里找到对应，否则这一列不成立。
- 任务改名时同步改这一行，不留旧行。
- 校验：python3 ~/.codex/skills/entrypoint-first/scripts/check_entrypoints.py --file AGENTS.md

## 怎么写诊断列

写现象加动作，不写原因分析。例：

- 启动日志里的名字与验证对象不符：改命令行参数，不要改默认值。
- 报错找不到模块：改用入口表里的 venv，并补包路径。
- 报错文件指纹不符：先确认是否改了共享代码，是就更新 pin 并记录原因。
- 增量跑出来的数字和基线一模一样：先确认产物是不是旧的。
