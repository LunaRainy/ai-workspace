import contextlib
import io
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from scripts.workspace import ROOT, copy_plan, install_plan, project_plan, validate


class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.home = Path(self.temp.name)
        self.redirect = contextlib.redirect_stdout(io.StringIO())
        # Keep test output readable; restore it even on failure.
        self.redirect.__enter__()
        self.addCleanup(self.redirect.__exit__, None, None, None)

    def test_repository_validation(self):
        self.assertEqual(validate(), [])

    def test_preview_creates_nothing(self):
        plan = install_plan("both", self.home, self.home / ".codex")
        self.assertEqual(copy_plan(plan), 0)
        self.assertEqual(list(self.home.iterdir()), [])

    def test_install_both_and_repeat(self):
        plan = install_plan("both", self.home, self.home / ".codex")
        self.assertEqual(copy_plan(plan, True), 0)
        self.assertEqual(copy_plan(plan, True), 0)
        self.assertEqual((self.home / ".codex/AGENTS.md").read_bytes(), (ROOT / "rules/global.md").read_bytes())
        self.assertTrue((self.home / ".claude/skills/engineering-development/SKILL.md").is_file())
        self.assertTrue((self.home / ".agents/skills/evidence-based-response/SKILL.md").is_file())
        self.assertFalse((self.home / ".codex/config.toml").exists())

    def test_conflict_preserves_existing(self):
        dest = self.home / "existing.md"
        dest.write_text("my own rules", encoding="utf-8")
        self.assertEqual(copy_plan([(ROOT / "rules/global.md", dest)], True), 1)
        self.assertEqual(dest.read_text(encoding="utf-8"), "my own rules")

    def test_project_init(self):
        plan = project_plan(self.home)
        self.assertEqual(copy_plan(plan, True), 0)
        self.assertTrue((self.home / "AGENTS.md").is_file())
        self.assertTrue((self.home / "CLAUDE.md").is_file())
        self.assertTrue((self.home / "docs/ai/handoff.md").is_file())

    def test_invalid_project(self):
        with self.assertRaises(ValueError):
            project_plan(self.home / "missing")

    def test_custom_codex_home(self):
        plan = install_plan("codex", self.home, self.home / "custom")
        self.assertEqual(copy_plan(plan, True), 0)
        self.assertTrue((self.home / "custom/AGENTS.md").is_file())
        self.assertFalse((self.home / ".claude").exists())

    def test_dsh_install(self):
        with patch.dict("os.environ", {"DSH_HOME": str(self.home / "dsh-custom")}):
            plan = install_plan("dsh", self.home, self.home / ".codex")
        self.assertEqual(copy_plan(plan, True), 0)
        self.assertTrue((self.home / "dsh-custom/AGENTS.md").is_file())
        self.assertTrue((self.home / "dsh-custom/skills/portable-memory/SKILL.md").is_file())
        self.assertFalse((self.home / ".codex").exists())

    def test_skills_only_all_clients_keep_existing_rules(self):
        rules = self.home / ".codex/AGENTS.md"
        rules.parent.mkdir()
        rules.write_bytes(b"custom")
        with patch.dict(os.environ, {"DSH_HOME": str(self.home / ".dsh")}):
            plan = install_plan("all", self.home, rules.parent, skills_only=True)
        self.assertEqual(copy_plan(plan, True), 0)
        self.assertEqual(rules.read_bytes(), b"custom")
        self.assertFalse((self.home / ".claude/CLAUDE.md").exists())
        self.assertFalse((self.home / ".dsh/AGENTS.md").exists())
        for client in (".agents", ".claude", ".dsh"):
            base = self.home / client / "skills/portable-memory"
            self.assertTrue((base / "scripts/session.py").is_file())
            self.assertTrue((base / "memory/templates/profile.md").is_file())

    def test_installed_tools_work_outside_checkout(self):
        project = self.home / "项目"
        project.mkdir()
        data = self.home / "data"
        env = dict(os.environ, AI_WORKSPACE_HOME=str(data), DSH_HOME=str(self.home / "dsh"))
        scripts = self.home / "dsh/skills/portable-memory/scripts"

        def run(path, *args):
            return subprocess.run([sys.executable, str(path), *args], env=env,
                                  cwd=project, capture_output=True, encoding="utf-8", check=True).stdout

        install = [ROOT / "scripts/workspace.py", "install", "--target", "dsh", "--skills-only"]
        run(*install)
        self.assertFalse(scripts.exists())
        run(*install, "--apply")
        self.assertFalse(data.exists())
        self.assertFalse((self.home / "dsh/AGENTS.md").exists())
        run(scripts / "session.py", "handoff", "--project", ".", "--task", "跨会话",
            "--next", "复测 📡", "--apply")
        out = run(scripts / "session.py", "resume", "--project", ".")
        self.assertIn("复测 📡", out)
        self.assertFalse((scripts / "__pycache__").exists())
        self.assertFalse((data / "archive.sqlite3").exists())
        run(scripts / "archive.py", "init-memory")
        self.assertEqual((data / "memory/profile.md").read_bytes(),
                         (ROOT / "memory/templates/profile.md").read_bytes())
        export = self.home / "example.json"
        export.write_text('[{"mapping":{"node":{"message":{"content":{"parts":["串口📡"]}}}}}]',
                          encoding="utf-8")
        run(scripts / "archive.py", "import-chatgpt", str(export))
        self.assertIn("串口📡", run(scripts / "archive.py", "search", "串口"))

    def test_invalid_skill_metadata(self):
        skills = self.home / "skills/wrong"
        skills.mkdir(parents=True)
        (skills / "SKILL.md").write_text("---\nname: mismatch\ndescription: test\n---\nBody\n", encoding="utf-8")
        self.assertTrue(any("directory mismatch" in error for error in validate(self.home)))


if __name__ == "__main__":
    unittest.main()
