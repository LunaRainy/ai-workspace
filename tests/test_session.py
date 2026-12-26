from contextlib import redirect_stderr, redirect_stdout
import io
from pathlib import Path
import subprocess
import tempfile
import unittest

from scripts import session


class SessionTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.home = self.root / "private"
        self.project = self.root / "项目 A"
        self.project.mkdir()
        self.fields = ["--task", "串口丢帧", "--next", "复测边界"]

    def cli(self, action, *args, code=0):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            result = session.main(["--home", str(self.home), action,
                                   "--project", str(self.project), *args])
        self.assertEqual(result, code, err.getvalue())
        return out.getvalue(), err.getvalue()

    def git(self, *args):
        return subprocess.run(
            ["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
             "-c", "commit.gpgSign=false", *args], cwd=self.project,
            check=True, capture_output=True, encoding="utf-8",
        ).stdout.strip()

    def test_empty_resume_and_preview_write_nothing(self):
        start, _ = self.cli("resume")
        self.assertIn("暂无交接", start)
        out, err = self.cli("handoff", *self.fields)
        self.assertIn("未提供验证结果", out)
        self.assertIn("仅预览", err)
        self.assertFalse(self.home.exists())
        self.assertEqual(list(self.project.iterdir()), [])

    def test_latest_record_only_and_same_name_isolation(self):
        self.cli("handoff", *self.fields, "--done", "旧记录", "--apply")
        self.cli("handoff", *self.fields, "--done", "补充边界用例",
                 "--check", "测试通过", "--check", "构建失败", "--pending", "真机", "--apply")
        self.assertEqual(len(list(self.home.rglob("*.json"))), 2)
        out, _ = self.cli("resume")
        for value in ("串口丢帧", "补充边界用例", "测试通过", "构建失败", "真机", "复测边界"):
            self.assertIn(value, out)
        self.assertNotIn("旧记录", out)
        self.assertEqual(list(self.project.iterdir()), [])
        self.project = self.root / "other" / self.project.name
        self.project.mkdir(parents=True)
        self.assertNotIn("串口丢帧", self.cli("resume")[0])

    def test_git_counts_and_change_warning(self):
        self.git("init", "-b", "main")
        self.assertIn("(initial)", self.cli("resume")[0])
        tracked = self.project / "private-name"
        tracked.write_text("a", encoding="utf-8")
        self.git("add", ".")
        self.git("commit", "-m", "private-message")
        oid = self.git("rev-parse", "HEAD")
        self.cli("handoff", *self.fields, "--apply")
        self.assertNotIn("可能过期", self.cli("resume")[0])
        self.git("switch", "-c", "other")
        self.assertIn("可能过期", self.cli("resume")[0])
        self.git("switch", "main")
        tracked.write_text("bb", encoding="utf-8")
        self.git("add", ".")
        tracked.write_text("private-body", encoding="utf-8")
        (self.project / "private-untracked").touch()
        out, _ = self.cli("resume")
        for value in (f"main @ {oid}", "已暂存 1", "未暂存 1", "未跟踪项 1", "可能过期"):
            self.assertIn(value, out)
        self.assertNotIn("private-", out)

    def test_bounded_docs_and_no_automatic_private_reads(self):
        docs = self.project / "docs/ai"
        docs.mkdir(parents=True)
        state = "当前状态" + "例" * session.DOC_LIMIT + "不应显示"
        (docs / "state.md").write_text(state, encoding="utf-8-sig")
        (docs / "handoff.md").write_text("项目交接", encoding="utf-8")
        (docs / "decisions.md").write_text("不应显示", encoding="utf-8")
        (self.home / "memory").mkdir(parents=True)
        (self.home / "memory/profile.md").write_text("不应显示", encoding="utf-8")
        self.cli("handoff", *self.fields, "--apply")
        out, _ = self.cli("resume")
        for value in ("当前状态", "已截断", "项目交接", "串口丢帧"):
            self.assertIn(value, out)
        self.assertNotIn("不应显示", out)
        self.assertEqual((docs / "state.md").read_text(encoding="utf-8-sig"), state)

    def test_missing_project_and_broken_git_fail(self):
        (self.project / ".git").write_text("invalid", encoding="utf-8")
        self.cli("handoff", *self.fields, "--apply", code=1)
        self.project = self.root / "missing"
        self.cli("resume", code=1)
        self.assertFalse(self.home.exists())

    def test_reject_storage_inside_project_or_git(self):
        self.home = self.project / "data"
        self.cli("handoff", *self.fields, "--apply", code=1)
        self.assertFalse(self.home.exists())
        self.home = self.root / "other-git" / "data"
        self.home.parent.mkdir()
        (self.home.parent / ".git").touch()
        self.cli("handoff", *self.fields, "--apply", code=1)
        self.assertFalse(self.home.exists())

    def test_reject_redirected_storage_and_docs(self):
        self.home.mkdir()
        try:
            (self.home / "handoffs").symlink_to(self.project, target_is_directory=True)
        except OSError as exc:
            self.skipTest(f"Symlinks unavailable: {exc}")
        self.cli("handoff", *self.fields, "--apply", code=1)
        self.assertEqual(list(self.project.iterdir()), [])
        self.home = self.root / "new-home"
        docs = self.project / "docs/ai"
        docs.mkdir(parents=True)
        external = self.root / "private.md"
        external.write_text("hidden", encoding="utf-8")
        (docs / "state.md").symlink_to(external)
        out, err = self.cli("resume", code=1)
        self.assertNotIn("hidden", out + err)

    def test_invalid_latest_does_not_silently_restore_old_state(self):
        self.cli("handoff", *self.fields, "--apply")
        folder = next(self.home.rglob("*.json")).parent
        (folder / "9999.json").write_text("{}", encoding="utf-8")
        self.assertNotIn("串口丢帧", self.cli("resume", code=1)[0])
        self.cli("handoff", *self.fields, "--done", "x" * session.RECORD_LIMIT, "--apply", code=1)
        self.assertEqual(len(list(folder.glob("*.json"))), 2)


if __name__ == "__main__":
    unittest.main()
