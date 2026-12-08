# 运行前自检片段

按项目语言挑一段，放进入口脚本顶部。目标是错了立刻停，并打印正确做法。

## Python 环境断言

import os, sys
from pathlib import Path

EXPECTED = Path("/repo/.venv/bin/python")
if Path(sys.executable).resolve() != EXPECTED.resolve():
    sys.exit(f"wrong interpreter: {sys.executable}; expected {EXPECTED}")
for extra in ("/repo", "/repo/benchmarks"):
    if extra not in sys.path:
        sys.path.insert(0, extra)
try:
    import target_module  # noqa: F401
except ImportError as exc:
    sys.exit(f"missing dependency: {exc}; check the entrypoint table")

## Bash 环境断言

set -euo pipefail
: "${PROJECT_VENV:?set PROJECT_VENV to the project venv}"
[ -x "$PROJECT_VENV/bin/python" ] || { echo "no python at $PROJECT_VENV/bin/python" >&2; exit 1; }
case ":$LD_LIBRARY_PATH:" in *":/opt/vendor/lib:"*) ;; *) echo "LD_LIBRARY_PATH missing /opt/vendor/lib" >&2; exit 1;; esac

## 指纹检查

import hashlib, json, sys
from pathlib import Path

auth = json.loads(Path("authorization.json").read_text())
for path, sha in auth["source_sha256"].items():
    actual = hashlib.sha256(Path(path).read_bytes()).hexdigest()
    if actual != sha:
        sys.exit(f"pinned file changed: {path}; update the pin with a recorded reason")

## 干跑

在真正加载模型或跑长任务之前，先只读配置、校验 schema、打印将要执行的参数，然后退出。流水线加 --check，和正式运行共用同一条参数解析路径。

## 诊断列怎么写

写现象和动作，不写原因分析：

- 报错找不到模块：改用入口表里的 venv，并补包路径。
- 报错版本不匹配：缺厂商库路径，按表里的环境变量设置。
- 报错文件指纹不符：先确认是否改了共享代码，是就更新 pin 并记录原因。
- 进度数字不对：检查脚本里是否写死了格子数。
