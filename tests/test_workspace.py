import contextlib
import io
from pathlib import Path
import tempfile
import unittest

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
        from unittest.mock import patch
        with patch.dict("os.environ", {"DSH_HOME": str(self.home / "dsh-custom")}):
            plan = install_plan("dsh", self.home, self.home / ".codex")
        self.assertEqual(copy_plan(plan, True), 0)
        self.assertTrue((self.home / "dsh-custom/AGENTS.md").is_file())
        self.assertTrue((self.home / "dsh-custom/skills/portable-memory/SKILL.md").is_file())
        self.assertFalse((self.home / ".codex").exists())

    def test_invalid_skill_metadata(self):
        skills = self.home / "skills/wrong"
        skills.mkdir(parents=True)
        (skills / "SKILL.md").write_text("---\nname: mismatch\ndescription: test\n---\nBody\n", encoding="utf-8")
        self.assertTrue(any("directory mismatch" in error for error in validate(self.home)))


if __name__ == "__main__":
    unittest.main()
