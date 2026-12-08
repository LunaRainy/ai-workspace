# 用户级常驻规则

global.md 是 Codex 与 Claude Code 共用的最小常驻规则源。安装器分别复制至 ~/.codex/AGENTS.md 和 ~/.claude/CLAUDE.md（Codex 尊重 CODEX_HOME）。

已有不同内容时，安装器报告冲突并保留原文件。请人工审查和合并；不要覆盖已有的个人或组织约束。Skill 只在相关任务中加载，避免将所有详细规范塞进全局指令。