#!/usr/bin/env python3
"""Install reusable instructions and initialize project context without overwriting files."""
import argparse
import json
import os
from pathlib import Path
import re
import sys
import tomllib

ROOT = Path(__file__).resolve().parents[1]
PORTABLE_FILES = (
    "scripts/archive.py", "scripts/session.py",
    "memory/templates/profile.md", "memory/templates/preferences.md",
    "memory/templates/projects.md", "memory/templates/candidates.md",
)


def validate(root=ROOT):
    errors = []
    skills = root / "skills"
    if not skills.is_dir():
        return ["Missing skills directory"]
    folders = sorted(p for p in skills.iterdir() if p.is_dir())
    if not folders:
        errors.append("No skills found")
    for folder in folders:
        path = folder / "SKILL.md"
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
            if not lines or lines[0] != "---":
                raise ValueError("Missing opening frontmatter")
            end = lines.index("---", 1)
            metadata = {}
            for line in lines[1:end]:
                key, sep, value = line.partition(":")
                if not sep or key in metadata:
                    raise ValueError("Invalid or duplicate metadata")
                metadata[key] = value.strip()
            name = metadata.get("name", "")
            if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) or len(name) > 64 or name != folder.name:
                raise ValueError("Invalid name or directory mismatch")
            if not 0 < len(metadata.get("description", "")) <= 1024:
                raise ValueError("Invalid description")
            if not any(s.strip() for s in lines[end + 1:]):
                raise ValueError("Missing instructions")
        except (OSError, ValueError) as exc:
            errors.append(f"{path}: {exc}")
    for relative, loader in (
        ("mcp/claude.example.json", json.loads),
        ("mcp/codex.example.toml", tomllib.loads),
    ):
        try:
            loader((root / relative).read_text(encoding="utf-8"))
        except (OSError, ValueError) as exc:
            errors.append(f"{relative}: {exc}")
    for name in (
        "README.md", "AGENTS.md", "CLAUDE.md", "rules/global.md",
        "context/templates/AGENTS.md", "context/templates/CLAUDE.md",
        "context/templates/project.md", "context/templates/state.md",
        "context/templates/decisions.md", "context/templates/handoff.md",
        "skills/portable-memory/SKILL.md", "workflows/handoff.md", *PORTABLE_FILES,
    ):
        if not (root / name).is_file():
            errors.append(f"Missing {name}")
    return errors


def install_plan(target, home, codex_home, root=ROOT, *, skills_only=False):
    plan = []
    locations = {
        "codex": (codex_home / "AGENTS.md", home / ".agents/skills"),
        "claude": (home / ".claude/CLAUDE.md", home / ".claude/skills"),
    }
    dsh_home = Path(os.environ.get("DSH_HOME") or home / ".dsh").expanduser()
    locations["dsh"] = (dsh_home / "AGENTS.md", dsh_home / "skills")
    for client in ("codex", "claude", "dsh"):
        if target != client and target != "all" and not (target == "both" and client in ("codex", "claude")):
            continue
        rules, skills = locations[client]
        if not skills_only:
            plan.append((root / "rules/global.md", rules))
        for path in sorted((root / "skills").rglob("*")):
            if path.is_file() and not any(part.startswith(".") or part == "__pycache__" for part in path.relative_to(root / "skills").parts):
                plan.append((path, skills / path.relative_to(root / "skills")))
        # Preserve the scripts' relative paths to the blank templates. Never copy live data.
        for relative in PORTABLE_FILES:
            plan.append((root / relative, skills / "portable-memory" / relative))
    return plan


def project_plan(project, root=ROOT):
    if not project.is_dir():
        raise ValueError("Project must be an existing directory")
    base = root / "context/templates"
    return [
        (path, project / path.name if path.name in ("AGENTS.md", "CLAUDE.md")
         else project / "docs/ai" / path.name)
        for path in sorted(base.glob("*.md"))
    ]


def copy_plan(plan, apply=False):
    failures = 0
    for source, destination in plan:
        try:
            data = source.read_bytes()
            if destination.is_symlink():
                print(f"CONFLICT symlink: {destination}")
                failures += 1
            elif destination.exists():
                if destination.is_file() and destination.read_bytes() == data:
                    print(f"UNCHANGED {destination}")
                else:
                    print(f"CONFLICT keep existing: {destination}")
                    failures += 1
            elif apply:
                destination.parent.mkdir(parents=True, exist_ok=True)
                # Exclusive creation also protects against races after exists().
                with destination.open("xb") as stream:
                    stream.write(data)
                print(f"CREATED {destination}")
            else:
                print(f"WOULD CREATE {destination}")
        except OSError as exc:
            print(f"ERROR {destination}: {exc}", file=sys.stderr)
            failures += 1
    return 1 if failures else 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    subs = parser.add_subparsers(dest="command", required=True)
    subs.add_parser("validate")
    install = subs.add_parser("install")
    install.add_argument("--target", choices=("codex", "claude", "dsh", "both", "all"), default="both")
    install.add_argument("--skills-only", action="store_true", help="Skip global instruction files")
    install.add_argument("--apply", action="store_true")
    project = subs.add_parser("init-project")
    project.add_argument("--project", type=Path, required=True)
    project.add_argument("--apply", action="store_true")
    args = parser.parse_args(argv)
    errors = validate()
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    if args.command == "validate":
        print("Workspace structure and configuration syntax: OK")
        return 0
    if args.command == "install":
        home = Path.home()
        codex_home = Path(os.environ.get("CODEX_HOME") or home / ".codex").expanduser()
        plan = install_plan(args.target, home, codex_home, skills_only=args.skills_only)
        return copy_plan(plan, args.apply)
    try:
        return copy_plan(project_plan(args.project.expanduser().resolve()), args.apply)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1


if __name__ == "__main__":
    if os.name == "nt":
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    raise SystemExit(main())
