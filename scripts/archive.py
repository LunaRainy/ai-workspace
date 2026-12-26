#!/usr/bin/env python3
"""Local, provider-neutral ChatGPT conversation archive. Python 3.11+, no network."""
import argparse
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
MAX_EXPORT = 512 * 1024 * 1024


def data_home(value=None):
    path = Path(value or os.environ.get("AI_WORKSPACE_HOME") or Path.home() / ".ai-workspace").expanduser().resolve()
    if path == ROOT or ROOT in path.parents or any((p / ".git").exists() for p in (path, *path.parents)):
        raise ValueError("Private data must be outside Git worktrees")
    return path


def private_folder(home, *parts):
    """Keep child directories inside the selected private store, even through links."""
    folder = home.resolve().joinpath(*parts)
    if data_home(folder) != folder:
        raise ValueError("Refusing redirected private directory")
    return folder


def load_export(path):
    path = Path(path)
    if zipfile.is_zipfile(path):
        with zipfile.ZipFile(path) as z:
            names = [i for i in z.infolist() if Path(i.filename).name == "conversations.json"]
            if len(names) != 1 or names[0].file_size > MAX_EXPORT:
                raise ValueError("Expected one conversations.json <= 512 MiB in ZIP")
            raw = z.read(names[0])
    else:
        if path.stat().st_size > MAX_EXPORT:
            raise ValueError("Export exceeds 512 MiB; split JSON array locally")
        raw = path.read_bytes()
    data = json.loads(raw)
    if not isinstance(data, list):
        raise ValueError("Expected a ChatGPT conversations JSON array")
    return data


def connect(home, *, read_only=False):
    db = home / "archive.sqlite3"
    if db.is_symlink():
        raise ValueError("Refusing symlink database")
    if read_only:
        if not db.is_file():
            raise ValueError("Archive not found. Check --home or AI_WORKSPACE_HOME, or run import-chatgpt first")
        return sqlite3.connect(db.absolute().as_uri() + "?mode=ro", uri=True)
    home.mkdir(mode=0o700, parents=True, exist_ok=True)
    cx = sqlite3.connect(db)
    cx.execute("PRAGMA foreign_keys=ON")
    cx.executescript("""
    CREATE TABLE IF NOT EXISTS conversations(
      version TEXT PRIMARY KEY, source_id TEXT, title TEXT, updated REAL, raw_json TEXT NOT NULL
    );
    CREATE TABLE IF NOT EXISTS messages(
      version TEXT REFERENCES conversations(version), node TEXT, role TEXT, body TEXT,
      PRIMARY KEY(version,node)
    );
    """)
    return cx


def import_conversations(cx, data):
    added = skipped = 0
    with cx:
        for item in data:
            if not isinstance(item, dict) or not isinstance(item.get("mapping"), dict):
                raise ValueError("Unsupported conversation format; import rolled back")
            raw = json.dumps(item, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
            version = hashlib.sha256(raw.encode("utf-8")).hexdigest()
            cursor = cx.execute("INSERT OR IGNORE INTO conversations VALUES(?,?,?,?,?)",
                (version, str(item.get("id") or item.get("conversation_id") or version),
                 str(item.get("title") or ""), item.get("update_time"), raw))
            if cursor.rowcount == 0:
                skipped += 1
                continue
            added += 1
            for node, entry in item["mapping"].items():
                msg = entry.get("message") if isinstance(entry, dict) else None
                if not isinstance(msg, dict):
                    continue
                content = msg.get("content") or {}
                parts = content.get("parts", []) if isinstance(content, dict) else []
                body = "\n".join(p for p in parts if isinstance(p, str))
                if not body and isinstance(content, dict) and isinstance(content.get("text"), str):
                    body = content["text"]
                author = msg.get("author") or {}
                role = str(author.get("role") or "unknown") if isinstance(author, dict) else "unknown"
                if body:
                    cx.execute("INSERT INTO messages VALUES(?,?,?,?)", (version, node, role, body))
    return added, skipped


def search(cx, query, limit=10):
    terms = query.lower().split()
    if not terms or not 1 <= limit <= 100:
        raise ValueError("Nonempty query and limit 1..100 required")
    where = " AND ".join("instr(lower(c.title || ' ' || m.body), ?) > 0" for _ in terms)
    sql = ("SELECT c.version,c.title,m.node,m.role,m.body FROM messages m JOIN conversations c USING(version) "
           "WHERE " + where + " ORDER BY c.updated DESC,c.version,m.node LIMIT ?")
    results = []
    for version,title,node,role,body in cx.execute(sql, (*terms, limit)):
        # Locate first matching term rather than always showing the beginning.
        positions = [body.lower().find(term) for term in terms]
        start = max(0, min((p for p in positions if p >= 0), default=0) - 100)
        results.append(dict(version=version,title=title[:300],node=node,role=role,
                            excerpt=body[start:start+600]))
    return results


def init_memory(home):
    folder = private_folder(home, "memory")
    home.mkdir(mode=0o700, parents=True, exist_ok=True)
    folder.mkdir(mode=0o700, exist_ok=True)
    for name in ("profile.md", "preferences.md", "projects.md", "candidates.md"):
        source = ROOT / "memory/templates" / name
        target = folder / name
        if target.is_symlink():
            raise ValueError("Refusing symlink memory file")
        data = source.read_bytes()
        try:
            with target.open("xb") as f:
                f.write(data)
        except FileExistsError:
            continue


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--home", help="Private data directory outside Git")
    sub = p.add_subparsers(dest="cmd", required=True)
    i = sub.add_parser("import-chatgpt")
    i.add_argument("export", type=Path)
    sub.add_parser("stats")
    s = sub.add_parser("search")
    s.add_argument("query")
    s.add_argument("--limit", type=int, default=10)
    sh = sub.add_parser("show")
    sh.add_argument("version")
    sub.add_parser("init-memory")
    args = p.parse_args(argv)
    try:
        home = data_home(args.home)
        if args.cmd == "init-memory":
            init_memory(home)
            print("Memory templates ready (existing files preserved)")
            return 0
        data = load_export(args.export) if args.cmd == "import-chatgpt" else None
        with closing(connect(home, read_only=args.cmd != "import-chatgpt")) as cx:
            if args.cmd == "import-chatgpt":
                added, skipped = import_conversations(cx, data)
                print(json.dumps(dict(added=added, unchanged=skipped)))
            elif args.cmd == "stats":
                print(json.dumps({k: cx.execute(q).fetchone()[0] for k,q in {
                    "versions":"SELECT count(*) FROM conversations",
                    "conversations":"SELECT count(DISTINCT source_id) FROM conversations",
                    "text_messages":"SELECT count(*) FROM messages"}.items()}))
            elif args.cmd == "search":
                print(json.dumps(search(cx, args.query, args.limit), ensure_ascii=False))
            else:
                row = cx.execute("SELECT raw_json FROM conversations WHERE version=?", (args.version,)).fetchone()
                if not row:
                    raise ValueError("Unknown version")
                print(row[0])
        return 0
    except (OSError, ValueError, sqlite3.Error, zipfile.BadZipFile) as exc:
        print(f"Archive error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    if os.name == "nt":
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    raise SystemExit(main())
