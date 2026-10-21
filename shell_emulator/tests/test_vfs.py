"""Тесты этапа 3: загрузка VFS из XML и обработка ошибок загрузки."""

import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))

from emulator.app import prepare_startup  # noqa: E402
from emulator.config import Config  # noqa: E402
from emulator.shell import Shell  # noqa: E402
from emulator.vfs import VfsError, load_vfs, resolve_path  # noqa: E402

VFS_DIR = os.path.join(HERE, "..", "vfs")


def vfs_file(name):
    """Вернуть путь к файлу VFS из каталога vfs/."""
    return os.path.join(VFS_DIR, name)


class LoadVfsTest(unittest.TestCase):
    """Загрузка корректных вариантов VFS."""

    def test_minimal(self):
        """Минимальная VFS содержит только корневой каталог."""
        self.assertEqual(load_vfs(vfs_file("minimal.xml")).stats(), (1, 0, 0))

    def test_base64_file(self):
        """Двоичный файл декодируется из base64."""
        vfs = load_vfs(vfs_file("several_files.xml"))
        png = vfs.get(["pixel.png"])
        self.assertTrue(png.data.startswith(b"\x89PNG"))

    def test_text_file_without_xml_indent(self):
        """Отступы XML удаляются из текстового файла."""
        vfs = load_vfs(vfs_file("deep.xml"))
        hosts = vfs.get(["etc", "hosts"]).data.decode("utf-8")
        self.assertTrue(hosts.startswith("127.0.0.1 localhost\n"))

    def test_deep_levels(self):
        """Файл на 4-м уровне вложенности доступен по пути."""
        vfs = load_vfs(vfs_file("deep.xml"))
        parts = ["home", "student", "projects", "emulator", "main.py"]
        self.assertFalse(vfs.get(parts).is_dir)
        self.assertEqual(vfs.get(parts).owner, "student")


class VfsErrorsTest(unittest.TestCase):
    """Ошибки загрузки VFS."""

    def test_errors(self):
        """Все ошибочные варианты выбрасывают VfsError."""
        for name in ("no_such_file.xml", "broken.xml",
                     "wrong_root.xml", "bad_base64.xml"):
            with self.subTest(name=name), self.assertRaises(VfsError):
                load_vfs(vfs_file(name))

    def test_duplicate_names(self):
        """Повторяющиеся имена в каталоге — ошибка формата."""
        with tempfile.NamedTemporaryFile(
            "w", suffix=".xml", delete=False, encoding="utf-8"
        ) as file:
            file.write('<vfs><file name="a"/><dir name="a"/></vfs>')
        self.addCleanup(os.remove, file.name)
        with self.assertRaises(VfsError):
            load_vfs(file.name)

    def test_startup_falls_back_to_empty_vfs(self):
        """При ошибке загрузки эмулятор работает с пустой VFS."""
        startup = prepare_startup(Config(vfs_path=vfs_file("broken.xml")))
        self.assertTrue(startup.errors)
        self.assertEqual(startup.shell.vfs.stats(), (1, 0, 0))


class PathAndInfoTest(unittest.TestCase):
    """Разбор путей и служебная команда vfs-info."""

    def test_resolve_path(self):
        """Учитываются «.», «..», абсолютные и относительные пути."""
        self.assertEqual(resolve_path(["home"], "student/./x"),
                         ["home", "student", "x"])
        self.assertEqual(resolve_path(["home"], "../../etc"), ["etc"])
        self.assertEqual(resolve_path(["home"], "/tmp"), ["tmp"])

    def test_vfs_info(self):
        """vfs-info показывает источник и число файлов."""
        shell = Shell(load_vfs(vfs_file("several_files.xml")))
        result = shell.execute("vfs-info")
        self.assertTrue(result.ok)
        self.assertIn("файлов: 4", result.output)

    def test_prompt_shows_cwd(self):
        """Приглашение содержит текущий каталог VFS."""
        self.assertTrue(Shell().prompt().endswith(":/$ "))


if __name__ == "__main__":
    unittest.main()
