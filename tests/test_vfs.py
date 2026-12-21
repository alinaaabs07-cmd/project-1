import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from vfs import VirtualFileSystem
from commands import CommandProcessor


class VFSTests(unittest.TestCase):
    def setUp(self):
        self.vfs = VirtualFileSystem.from_xml(ROOT / "data" / "vfs.xml")
        self.commands = CommandProcessor(self.vfs, {"vfs": "data/vfs.xml"})

    def test_root_listing(self):
        self.assertEqual(self.vfs.list_dir("/"), ["etc", "home", "welcome.txt"])

    def test_read_file(self):
        self.assertIn("Добро пожаловать", self.vfs.read_file("/welcome.txt"))

    def test_change_directory(self):
        self.vfs.change_dir("/home/student")
        self.assertEqual(self.vfs.pwd(), "/home/student")

    def test_mkdir(self):
        self.vfs.make_dir("/new")
        self.assertIn("new", self.vfs.list_dir("/"))

    def test_cat_command(self):
        self.assertIn("Привет", self.commands.execute("cat /home/student/hello.txt"))

    def test_unknown_command(self):
        with self.assertRaises(ValueError):
            self.commands.execute("unknown")

    def test_du(self):
        self.assertTrue(self.commands.execute("du /") .endswith("/"))


if __name__ == "__main__":
    unittest.main()
