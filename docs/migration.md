# ChatGPT → DSH 可迁移工作环境

## 数据分层

| 数据 | 位置 | 迁移策略 |
| --- | --- | --- |
| 通用规则、Skills、工作流 | 本仓库 | Git 版本控制 |
| 原始 ChatGPT 导出 | 用户私有目录/加密备份 | 原件保持不变 |
| 对话索引 | AI_WORKSPACE_HOME/archive.sqlite3 | 本地无 API 检索 |
| 已审核个人记忆 | AI_WORKSPACE_HOME/memory/ | 可读 Markdown |
| 本地会话交接 | AI_WORKSPACE_HOME/handoffs/ | 按项目路径分组的明文 JSON，换路径需核对归属 |
| Codex / DSH 原生会话 | 各自客户端数据目录 | 独立备份；不猜测内部格式 |
| 项目状态 | 项目 docs/ai/ | 项目内交接，遵守保密要求 |

## 实际迁移步骤

1. 在 ChatGPT 设置 → 数据控制申请导出；保存 ZIP 原件到仓库之外。单独复制设置中的 Memory summary、自定义指令、重要项目资料与待办；导出不保证包含所有记忆、附件、定时任务和 Work 状态。
2. 在本机运行以下命令（Windows 可用 py -3，Linux 可用 python3）。导入支持 ZIP 中唯一的 conversations.json 或直接 JSON 文件，保留每次不同的完整 JSON 版本与所有分支；重复导入相同内容自动去重。文件上限 512 MiB；不抽取附件字节、不写入 DSH 原生会话。
   
   ```sh
   python scripts/archive.py import-chatgpt /path/to/export.zip
   python scripts/archive.py stats
   python scripts/archive.py search "嵌入式 调试"
   python scripts/archive.py show VERSION_SHA256
   python scripts/archive.py init-memory
   ```
3. 核对对话数，抽查早期、近期、分支会话。将本人确认的背景和偏好整理进 memory 下的 Markdown，避免将全部历史或未审核摘要直接作为系统提示词。搜索使用子串匹配，中文可用空格分隔关键词。`stats`、`search` 和 `show` 只读已有数据库。看到 `Archive not found` 时先检查 `--home` 或 `AI_WORKSPACE_HOME`，尚未导入时再执行 `import-chatgpt`。搜索成功返回 `[]` 表示当前库里没有匹配项。
4. 安装 DSH 官方版本，先配置 API、权限和模型，再运行 `python scripts/workspace.py install --target dsh` 预览，确认后追加 `--apply`。可加 `--skills-only` 保留自己的全局规则。新会话测试四套 Skills。通过安装器部署的 portable-memory 已包含归档与[交接工具](../workflows/handoff.md)，让 Agent 按需读取已确认的本地记忆。
5. 对现有 Codex 项目使用原有 AGENTS.md 和 docs/ai/ 交接模板。记录当前分支、提交、未提交修改、构建/测试命令、已验证结果、未决事项。不要将公司仓库或凭据复制到公开仓库。
6. DSH 默认在 ~/.dsh（或 DSH_HOME）保存自身资料。按实际版本确认原生会话与凭据位置；停止客户端后做加密备份，避免复制运行中的数据库。DSH 记忆插件可作为后续增强，先检查源码、权限、上传行为及实际数据目录再启用。此仓库不自动安装第三方插件或启用 MCP。
7. 手工重建仍有价值的自动化任务和连接器；先使用只读权限。定时任务不能依赖未运行的本地进程。保留原订阅直到验收完成。

## 预算与验收

- 月预算可设 120 RMB，先进行一周实测。记录实际输入、缓存命中、输出/思考 Token、模型、任务完成情况与费用。先启用供应商可用的限额/告警；本仓库未实现强制扣费拦截。
- 常规任务使用经济模型，复杂任务按需切换；限制 Agent 重试、并行和无关文件读取。任务结束检查真实 diff 与测试结果。
- 用 evals/cases.md 比较新旧模型，再加入个人常用任务；分别检查技术正确性、中文表达、事实核查、长记忆召回和敏感议题完整性。
- 切换第二个模型、关闭网络，验证归档搜索仍可用；验证新的 Agent 会话能恢复项目状态。自动注入、语义召回和客户端体验需要实际测试，不把本地存储误认为原生跨会话记忆。
- 保持原始 ZIP、私有数据库和记忆 Markdown 的独立加密备份；SQLite 是明文文件，Git ignore 不是安全边界。禁止把真实数据放进 Git 工作树。删除某条记忆还需检查原始导出、归档及备份中的副本。

官方资料：[ChatGPT 导出](https://help.openai.com/en/articles/7260999-how-do-i-export-my-chatgpt-history-and-data)；[DSH](https://github.com/deepseek-ai/deepseek-harness)。
