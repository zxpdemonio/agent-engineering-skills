# Agent engineering skills

通用的编码代理研发规范。每份技能是一个目录，入口是 SKILL.md。这里没有具体项目、机器、地址或未公开的测量结果。示例里的数字只用来说明格式。

## 安装

在 Codex 里对每一份技能执行：

    install-skill-from-github.py --repo zxpdemonio/agent-engineering-skills --path skills/<name>

name 是下面的目录名。可以一次传多个 --path。

## 开发

- implementation-scope-control：先划出要改的差集，再改已有实现。探索和合入分开。
- code-review-and-quality：合并前的评审。按改动风险决定评审范围，不按固定轮数。
- code-simplification：行为不变的前提下，把已经能工作的代码改清楚。
- entrypoint-first：动手前先找仓库自己的入口，并确认这次实际跑的对象就是要验证的那个。

## 测试

- bug-repro-strict：用测试负责人的原始方法复现和验收。聚焦测试通过不等于正式验收通过。
- cpp-multithread-crash-debug：C 或 C++ 崩溃、数据竞争和内存破坏的取证顺序。先拿证据，再改所有权边界。

## 记录和对外文本

开发和测试的结论要落在这些技能里，不要只留在会话中。

- rd-record：一个题目一份当前记录。先读索引，再打开这一条。
- reader-facing-doc：设计、总结和测试报告按读者要做的判断来写。
- baseline-outcome-writing：对外结果只对照约定基线，不对照会话中途的坏结果。
- code-size-accounting：报代码量时同时说明基线、范围和口径。
- humanize-chinese-tech-writing：中文技术文档的措辞。不改事实，不另造实现。

## 许可

MIT。见 LICENSE。
