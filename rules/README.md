# 用户级常驻规则

global.md 是 Codex、Claude Code 和 DSH 共用的常驻规则源。安装位置分别为 ~/.codex/AGENTS.md、~/.claude/CLAUDE.md 和 ~/.dsh/AGENTS.md。Codex 和 DSH 分别尊重 CODEX_HOME 和 DSH_HOME。已有个人常驻规则时，可在安装命令中加 `--skills-only` 跳过此文件。

已有不同内容时，安装器报告冲突并保留原文件。请人工审查和合并；不要覆盖已有的个人或组织约束。Skill 只在相关任务中加载，避免将所有详细规范塞进全局指令。
