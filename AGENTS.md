# AI Workspace — repository instructions

- 本仓库维护可复用的 AI 规则、技能、工作流和工具，不存放真实私有上下文或凭据。
- 保持 rules、skills、context、workflows、mcp、evals 职责清晰。用户级规则保持简洁；任务专属细节按需加载。
- Skill 必须使用 skills/<name>/SKILL.md，name 与目录一致，description 明确触发场景。
- 安装脚本默认预览，不得覆盖既有不同内容的文件或自动配置 MCP 权限。
- 修改脚本时补充对应测试，运行 python scripts/workspace.py validate 和 python -m unittest discover -s tests -v。
- 更新 README 和受影响说明，区分静态检查、实际运行及尚未验证的客户端行为。
