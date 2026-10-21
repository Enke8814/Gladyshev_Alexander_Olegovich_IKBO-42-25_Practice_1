"""Тесты этапа 2: параметры командной строки и стартовый скрипт."""

import os
import sys
import tempfile
import unittest

sys.path.insert(
    0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src")
)

from emulator.app import prepare_startup  # noqa: E402
from emulator.config import debug_lines, parse_args  # noqa: E402
from emulator.errors import ShellError  # noqa: E402
from emulator.script import load_script  # noqa: E402


class ConfigTest(unittest.TestCase):
    """Проверка разбора параметров и отладочного вывода."""

    def test_all_params(self):
        """Оба параметра попадают в Config."""
        config = parse_args(["--vfs", "a.xml", "--script", "s.txt"])
        self.assertEqual(config.vfs_path, "a.xml")
        self.assertEqual(config.script_path, "s.txt")

    def test_no_params(self):
        """Без параметров оба значения не заданы."""
        config = parse_args([])
        self.assertIsNone(config.vfs_path)
        self.assertIsNone(config.script_path)

    def test_debug_lines_show_values(self):
        """Отладочный вывод содержит значения параметров."""
        text = "\n".join(debug_lines(parse_args(["--vfs", "a.xml"])))
        self.assertIn("a.xml", text)
        self.assertIn("не задан", text)


class ScriptTest(unittest.TestCase):
    """Проверка загрузки стартового скрипта."""

    def test_skips_comments_and_blank_lines(self):
        """Комментарии и пустые строки пропускаются, номера сохраняются."""
        with tempfile.NamedTemporaryFile(
            "w", suffix=".txt", delete=False, encoding="utf-8"
        ) as file:
            file.write("# comment\n\nls\n  cd /tmp  \n")
        self.addCleanup(os.remove, file.name)
        self.assertEqual(load_script(file.name), [(3, "ls"), (4, "cd /tmp")])

    def test_missing_script(self):
        """Отсутствующий скрипт — ShellError."""
        with self.assertRaises(ShellError):
            load_script("/нет/такого/файла.txt")

    def test_startup_reports_missing_script(self):
        """Ошибка загрузки скрипта попадает в сообщения запуска."""
        startup = prepare_startup(parse_args(["--script", "/нет/файла"]))
        self.assertEqual(startup.script, [])
        self.assertEqual(len(startup.errors), 1)


if __name__ == "__main__":
    unittest.main()
