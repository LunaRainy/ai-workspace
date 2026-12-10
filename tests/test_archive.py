import json
from pathlib import Path
import sqlite3
import tempfile
import unittest
import zipfile
from scripts.archive import ROOT, connect, data_home, import_conversations, init_memory, load_export, search


def fixture():
    return {"id":"synthetic","title":"调试","update_time":1,"current_node":"b","mapping":{
        "a":{"message":{"author":{"role":"user"},"content":{"parts":["STM32 串口 调试"]}}},
        "b":{"message":{"author":{"role":"assistant"},"content":{"parts":["检查 DMA"]}}},
        "c":{"message":{"author":{"role":"assistant"},"content":{"parts":["备用分支"]}}}
    }}


class ArchiveTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.home = Path(self.temp.name)
        self.cx = connect(self.home)
        self.addCleanup(self.cx.close)

    def test_import_idempotent_and_search(self):
        self.assertEqual(import_conversations(self.cx,[fixture()]),(1,0))
        self.assertEqual(import_conversations(self.cx,[fixture()]),(0,1))
        self.assertEqual(len(search(self.cx,"STM32 串口")),1)
        self.assertEqual(len(search(self.cx,"备用分支")),1)
        self.assertEqual(len(search(self.cx,"not present")),0)
        self.assertEqual(len(search(self.cx,"' OR 1=1")),0)

    def test_revision_retained(self):
        a=fixture()
        import_conversations(self.cx,[a])
        a["title"]="updated"
        self.assertEqual(import_conversations(self.cx,[a]),(1,0))
        self.assertEqual(self.cx.execute("SELECT count(*) FROM conversations").fetchone()[0],2)

    def test_rollback(self):
        with self.assertRaises(ValueError):
            import_conversations(self.cx,[fixture(),{}])
        self.assertEqual(self.cx.execute("SELECT count(*) FROM conversations").fetchone()[0],0)

    def test_zip(self):
        p=self.home/"sample.zip"
        with zipfile.ZipFile(p,"w") as z:
            z.writestr("conversations.json",json.dumps([fixture()]))
        self.assertEqual(load_export(p),[fixture()])

    def test_repository_rejected(self):
        with self.assertRaises(ValueError):
            data_home(ROOT/"private")

    def test_init_memory_preserves_existing(self):
        init_memory(self.home)
        p=self.home/"memory/profile.md"
        p.write_text("confirmed",encoding="utf-8")
        init_memory(self.home)
        self.assertEqual(p.read_text(encoding="utf-8"),"confirmed")


if __name__ == "__main__":
    unittest.main()
