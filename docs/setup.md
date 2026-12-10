# 客户端配置

## Codex / Claude Code

在仓库根目录执行：

```sh
python scripts/workspace.py install --target both
python scripts/workspace.py install --target both --apply
```

| 客户端 | 常驻规则 | Skills |
| --- | --- | --- |
| Codex | ~/.codex/AGENTS.md | ~/.agents/skills/ |
| Claude Code | ~/.claude/CLAUDE.md | ~/.claude/skills/ |

CODEX_HOME 已设置时，Codex 常驻规则使用该目录。若只安装某个客户端，将 both 改为 codex 或 claude。

已有相同内容直接跳过；不同内容报告冲突，不自动修改。需要更新时先检查差异、备份旧文件并人工合并，尤其是用户级规则。重新打开客户端后查看技能列表，明确调用相应技能进行测试。

在具体项目运行 init-project 可生成项目规则与上下文文件。项目级 Skill 也可手动复制至 .agents/skills/ 或 .claude/skills/，注意避免同名重复。

## ChatGPT

把 rules/global.md 中适合聊天的规则复制进自定义指令；需要专项任务时提供对应 Skill 文件以及项目上下文。此仓库不自动修改 ChatGPT 设置、聊天记忆或连接器；若客户端支持导入技能，可依照该客户端的导入流程操作。

## MCP

见 [MCP 配置指南](../mcp/README.md)。先接入只读工具并验证工具列表，不使用不必要的全局权限。

## 官方参考

- [Codex 技能与项目约定示例](https://developers.openai.com/blog/skills-agents-sdk)
- [OpenAI CLI 技能安装位置](https://developers.openai.com/api/reference/cli)
- [Codex 配置](https://developers.openai.com/docs/config-file/config-basic)
- [Claude Code Skills](https://code.claude.com/docs/en/skills)
- [Claude Code MCP](https://code.claude.com/docs/en/mcp)

## DeepSeek Harness (DSH)

`python scripts/workspace.py install --target dsh` 预览；加 `--apply` 安装。目标为 `$DSH_HOME/AGENTS.md` 与 `$DSH_HOME/skills/`，默认 ~/.dsh。both 仍仅表示 Codex + Claude Code；all 包含 DSH。已有不同内容时人工合并，不自动覆盖。

参考 [官方指令加载](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/context/agent-instructions/README.md) 和 [Skills 发现规则](https://github.com/deepseek-ai/deepseek-harness/blob/master/docs/subsystems/skills.md)。使用 DSH 自身的设置配置供应商、模型、权限与 MCP；不要复制订阅凭据。安装后在新会话检查 AGENTS.md 与四套 Skill，实际客户端加载需要本机验证。
