# AI Workspace

在 Codex、Claude Code 和 DSH 之间接续同一个项目。开工时核对上次进度和当前 Git 状态，收工时留下验证结果、待办和下一步。ChatGPT 可手动使用经检查的交接摘要。

## 先跑一次交接

需要 Git 和 Python 3.11+，只用标准库。下面以本仓库为示例，无需配置模型或安装技能。

```sh
git clone https://github.com/LunaRainy/ai-workspace.git
cd ai-workspace
python scripts/workspace.py validate
python scripts/session.py resume --project .
python scripts/session.py handoff --project . --task "熟悉工作流" --done "查看项目状态" --next "运行单元测试"
```

最后一条只打印交接草稿。检查后在该命令末尾加 `--apply` 保存，再运行 `resume` 就能看到刚才的记录。实际使用时把 `.` 换成目标项目根目录。用 `--check` 记录执行过的命令和结果，用 `--pending` 标记未验证项。

交接默认保存在仓库外的 `~/.ai-workspace/handoffs/`，同一路径的项目可跨客户端读取。脚本只在本地处理，输出可能包含私有文字，分享前请检查。[完整示例和限制](workflows/handoff.md)

## 选择安装方式

已经有自己的全局指令时，建议只安装四套技能及配套脚本。

```sh
python scripts/workspace.py install --target codex --skills-only
python scripts/workspace.py install --target codex --skills-only --apply
```

目标可选 `codex`、`claude`、`dsh`、`both`（Codex 和 Claude Code）或 `all`（三者）。去掉 `--skills-only` 会同时安装仓库的全局规则。默认预览，加 `--apply` 才写入。已有不同内容的文件会保留并报告冲突，其他缺失文件仍可创建。安装后在新会话验证技能是否可用。

Windows 若 python 不可用，尝试 py -3。Linux/macOS 可使用 python3。WSL 和 Windows 使用各自的 HOME，分别安装。

## 日常使用

| 场景 | 可以直接交给助手的请求 | 参考 |
| --- | --- | --- |
| 开工 | 用 portable-memory 恢复当前项目，核对上次交接和 Git 差异，再继续第一项待办。 | [跨会话交接](workflows/handoff.md) |
| 改代码 | 先复现失败，解释根因，做最小修复并跑回归。列出实际命令和结果。 | [工程开发](workflows/development.md) |
| 调板 | 分开列出已有证据和假设，设计能区分原因的测量，注明哪些还没上板。 | [嵌入式调试](workflows/embedded-debug.md) |
| 选方案 | 按接口、延迟、资源占用和维护成本比较方案，标注来源和待测项。 | [技术研究](workflows/research.md) |
| 收工 | 预览本次交接，写明改动、验证结果、阻塞和下一步，暂不保存。 | [交接命令](workflows/handoff.md) |

安装位置、MCP 注册方法及 ChatGPT 手动使用方式见 [客户端指南](docs/setup.md)。如何控制上下文体积、迭代工作流和评估效果见 [维护指南](docs/maintenance.md)。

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
| [scripts/](scripts/) | 安装、项目初始化、交接、归档和验证工具 |
| [tests/](tests/) | 脚本回归和隔离安装测试 |
| [docs/](docs/) | 客户端安装与维护指南 |

## 建立新项目的上下文

```sh
python scripts/workspace.py init-project --project /path/to/project
python scripts/workspace.py init-project --project /path/to/project --apply
```

生成 AGENTS.md、CLAUDE.md 及 docs/ai/ 下的项目背景、当前状态、决策记录和交接模板。已有文件保留。填入真实的构建命令、目标平台、验收方式和当前任务，不要把占位符当成事实。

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
