"""Тесты этапа 5: команда chown меняет владельца только в памяти."""

import hashlib
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))

from emulator.shell import Shell  # noqa: E402
from emulator.vfs import load_vfs  # noqa: E402

DEEP_VFS = os.path.join(HERE, "..", "vfs", "deep.xml")


def file_hash(path):
    """Вернуть SHA-256 содержимого файла."""
    with open(path, "rb") as file:
        return hashlib.sha256(file.read()).hexdigest()


class ChownTest(unittest.TestCase):
    """Команда chown."""

    def setUp(self):
        """Загрузить VFS заново для каждого теста."""
        self.shell = Shell(load_vfs(DEEP_VFS))
        self.vfs = self.shell.vfs

    def owner(self, *parts):
        """Вернуть владельца узла по списку имён."""
        return self.vfs.get(list(parts)).owner

    def test_chown_file(self):
        """chown меняет владельца файла, ls -l показывает нового."""
        self.assertTrue(self.shell.execute("chown guest /etc/hosts").ok)
        self.assertEqual(self.owner("etc", "hosts"), "guest")
        self.assertIn("guest", self.shell.execute("ls -l /etc").output)

    def test_chown_with_group_and_relative_path(self):
        """Формат владелец:группа и относительный путь."""
        self.shell.execute("cd /home")
        self.assertTrue(self.shell.execute("chown root:wheel guest").ok)
        self.assertEqual(self.owner("home", "guest"), "root:wheel")
        self.assertEqual(self.owner("home", "guest", "hello.txt"), "guest")

    def test_chown_recursive(self):
        """chown -R меняет владельца всего поддерева."""
        self.assertTrue(self.shell.execute("chown -R admin /var").ok)
        owners = {node.owner for node in self.vfs.walk(self.vfs.get(["var"]))}
        self.assertEqual(owners, {"admin"})
        self.assertEqual(self.owner("etc"), "root")

    def test_xml_not_modified(self):
        """Исходный XML-файл VFS не изменяется."""
        before = file_hash(DEEP_VFS)
        self.shell.execute("chown -R nobody /")
        self.assertEqual(file_hash(DEEP_VFS), before)
        self.assertEqual(load_vfs(DEEP_VFS).get(["etc"]).owner, "root")

    def test_errors_do_not_change_vfs(self):
        """Ошибки chown; при ошибке пути VFS не меняется."""
        cases = {
            "chown": "пропущен операнд",
            "chown guest": "пропущен операнд",
            "chown 1bad /etc": "неверный владелец",
            "chown -x guest /etc": "неверный ключ",
            "chown guest /etc /nope": "нет такого",
        }
        for line, message in cases.items():
            with self.subTest(line=line):
                result = self.shell.execute(line)
                self.assertFalse(result.ok)
                self.assertIn(message, result.output)
        self.assertEqual(self.owner("etc"), "root")


if __name__ == "__main__":
    unittest.main()
