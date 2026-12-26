# 跨会话交接

在 ai-workspace 根目录或已安装的 `portable-memory` 技能目录执行以下命令。将 `/path/to/project` 换成目标项目根目录，两次会话使用同一路径。仅需 Git 和 Python 3.11+。

## 开工时核对现场

```sh
python scripts/session.py resume --project "/path/to/project"
```

1. 先读目标项目的开发指令。核对当前分支、提交和改动，再看最近一条本地交接及项目的 `docs/ai/state.md` 和 `docs/ai/handoff.md`。两份文档各取前 1600 个字符，截断时有提示。
2. 如果出现“Git 状态已变化”，先运行 `git status --short --branch`，按需查看 `git diff` 和 `git diff --cached`。判断哪些结论仍适用，保留他人修改。切换分支后同一路径仍会显示上次交接。
3. 用当前需求确定目标和验收方式。历史记录只提供线索。需要时再读 `project.md` 和 `decisions.md`，或用 `archive.py search` 定位旧讨论。

脚本只显示本地 Git 的分支、提交、已暂存、未暂存、冲突及未跟踪项计数。未跟踪目录可能计为一项，重命名按删除和新增统计。同一文件可同时计入已暂存和未暂存。计数相同仍可能有内容变化。项目根目录没有 `.git` 时会标明未采集版本。

## 收工时记录证据

下面用一个虚构的串口调试任务展示填写方式。替换成实际结果再保存。

```sh
python scripts/session.py handoff --project "/path/to/project" --task "定位串口丢帧" --done "rx.c 修复跨缓冲区拼帧" --check "ctest -R rx 退出码 0，主机测试 3/3 通过" --pending "未连接开发板" --next "上板连续发送跨边界帧并核对序号"
```

- `--task` 和 `--next` 必填。可重复使用 `--done`、`--check`、`--pending`，分别记录关键文件及改动、命令和实际结果、阻塞或未验证项。脚本不会执行参数里的命令。缺少结果时明确显示“未提供验证结果”。
- 默认打印 Markdown 草稿。审阅后在同一条命令末尾加 `--apply`，每次新建一份带 UTC 时间的 JSON，保留旧记录。单条序列化后最多 16384 个字符。保存不会修改项目文件。
- 需要跨机器协作时，把审查过的进展写入项目已有状态文档。长期决定放入 `decisions.md`，稳定背景放入 `project.md`。只向 ChatGPT 等外部服务提供已获准分享的摘要。

## 私有目录和恢复边界

- 默认目录为 `~/.ai-workspace/handoffs/<项目路径摘要>/`。可设置 `AI_WORKSPACE_HOME` 或在子命令前传 `--home`，例如 `python scripts/session.py --home "/private/ai" resume --project "/path/to/project"`。交接目录必须在 Git 工作树和目标项目之外。
- 项目键来自规范化绝对路径。同名项目、不同检出目录分别保存。移动项目或更换系统后需要手动迁移，复用旧路径时要核实记录归属。最新记录损坏时会报错，保留原件并检查更早的 JSON。
- 本地记录是明文，命令参数可能留在终端历史里。避免写入密钥、内部日志和私人身份信息。`resume` 不读取聊天数据库、个人资料、文件差异或远端地址。命令行和助手工具的输出仍可能进入对话，分享前先审查。
