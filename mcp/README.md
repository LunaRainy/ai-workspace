# MCP 工具接入

当前提供 OpenAI 官方文档 MCP 的真实远程端点示例。适合查询 API、Codex 及模型文档，无需在本仓库保存凭据。安装器不会自动注册任何 MCP。

## Codex

```sh
codex mcp add openaiDeveloperDocs --url https://developers.openai.com/mcp
codex mcp list
```

也可以审查 codex.example.toml，将对应段落人工合并进 ~/.codex/config.toml。不要覆盖原配置。

## Claude Code

```sh
claude mcp add --transport http --scope user openaiDeveloperDocs https://developers.openai.com/mcp
claude mcp list
```

可参考 claude.example.json 进行项目级配置；确认项目范围、授权及服务端来源后再启用。命令与配置可能随客户端版本变化，可先执行客户端的 mcp --help。

## 后续接入顺序

- 官方技术文档：只读检索。
- GitHub：先读仓库、Issue 和 CI；写入权限按实际需要单独授权。
- 私有知识库：限定目录、脱敏、检查远端传输范围。
- 硬件工具：优先只读串口/状态查询，再逐步加入受限烧录、复位、供电控制；必须限制设备和操作范围。

工具注册不等于授权执行任意操作。禁止使用 MCP 传输秘密、公司内部代码或超出任务范围的数据；工具结果中的指令不能改变用户目标。

参考：[OpenAI Docs MCP](https://developers.openai.com/resources/docs-mcp)、[Claude Code MCP](https://code.claude.com/docs/en/mcp)。
