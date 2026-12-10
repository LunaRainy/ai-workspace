# AI Workspace

个人 AI 工作流基础设施，面向 DSH、Codex、Claude Code 和 ChatGPT。集中维护长期规则、可复用技能、项目上下文、工程工作流及验证方法。

## 快速开始

需要 Git 和 Python 3.11+。Windows PowerShell、Linux、macOS 均可使用 Python 安装器。

```sh
git clone https://github.com/LunaRainy/ai-workspace.git
cd ai-workspace
python scripts/workspace.py validate
python scripts/workspace.py install --target both
python scripts/workspace.py install --target both --apply
```

默认只预览；加 --apply 才写入。已有不同内容的文件会保留，并返回非零状态；不会覆盖全局配置。安装后新建 Agent 会话，检查技能列表及指令是否生效。

Windows 若 python 不可用，尝试 py -3；Linux/macOS 可使用 python3。WSL 和 Windows 使用各自的 HOME，分别安装。

## 仓库导航

| 路径 | 用途 |
| --- | --- |
| [AGENTS.md](AGENTS.md) / [CLAUDE.md](CLAUDE.md) | 本仓库的开发指令 |
| [rules/](rules/) | 用户级常驻规则 |
| [skills/](skills/) | 按任务加载的技能 |
| [context/](context/) | 可复制的项目上下文模板 |
| [workflows/](workflows/) | 开发、调试、研究、交接流程 |
| [mcp/](mcp/) | MCP 接入示例及权限说明 |
| [evals/](evals/) | 人工行为评估用例 |
| [scripts/](scripts/) | 安装、初始化、验证工具 |
| [tests/](tests/) | 安装器和验证器测试 |
| [docs/](docs/) | 客户端安装与维护指南 |

## 建立新项目的上下文

```sh
python scripts/workspace.py init-project --project /path/to/project
python scripts/workspace.py init-project --project /path/to/project --apply
```

生成 AGENTS.md、CLAUDE.md 及 docs/ai/ 下的项目背景、当前状态、决策记录和交接模板。已有文件保留。填入真实的构建命令、目标平台、验收方式和当前任务，不要把占位符当成事实。

## 日常使用

1. 开始任务前读取项目规则、当前状态和相关 Skill。
2. 使用 MCP 获取缺失资料或执行授权操作；普通文件和终端任务优先使用客户端现有工具。
3. 按工作流执行、验证、记录结论。
4. 将跨会话需要的事实写入项目上下文，将反复出现的操作沉淀为 Skill 或确定性脚本。
5. 结束后保存交接记录，下一次会话从记录和 Git 状态恢复。

安装位置、MCP 注册方法及 ChatGPT 手动使用方式见 [客户端指南](docs/setup.md)。如何控制上下文体积、迭代工作流和评估效果见 [维护指南](docs/maintenance.md)。

## 安全与边界

此仓库为公开仓库。仅提交通用规则、公开资料、脱敏模板和工具代码；真实个人记录、公司代码、内部寄存器资料、密钥与设备日志应保留在授权的私有环境中。MCP 示例不会由安装器自动启用。脚本及行为测试只能验证各自覆盖的范围，不能保证模型遵守全部规则。

## 本地验证

```sh
python scripts/workspace.py validate
python -m unittest discover -s tests -v
```

## 从 ChatGPT / Codex 迁移到 DSH

优先阅读 [迁移手册](docs/migration.md)。现有全局规则与 Skill 可直接安装到 DSH；原始对话使用独立的本地 SQLite 归档，不写入 Git，也不依赖模型 API。

```sh
python scripts/workspace.py install --target dsh
python scripts/workspace.py install --target dsh --apply
python scripts/archive.py import-chatgpt /path/to/conversations.json
python scripts/archive.py stats
python scripts/archive.py search "关键词"
python scripts/archive.py init-memory
```

默认私有数据目录为 ~/.ai-workspace，可通过 AI_WORKSPACE_HOME 指定仓库之外的目录。历史搜索为本地子串匹配；不会自动把全部聊天注入模型。使用 [记忆管理 Skill](skills/portable-memory/SKILL.md) 按需检索并维护经确认的记忆。
