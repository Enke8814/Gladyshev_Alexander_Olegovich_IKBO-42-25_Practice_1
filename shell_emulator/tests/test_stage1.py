"""Тесты этапа 1: парсер, команды-заглушки, exit, обработка ошибок."""

import os
import sys
import unittest

sys.path.insert(
    0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src")
)

from emulator.parser import parse_line  # noqa: E402
from emulator.shell import Shell  # noqa: E402
from emulator.system_info import window_title  # noqa: E402


class ParserTest(unittest.TestCase):
    """Проверка разбора строки на команду и аргументы."""

    def test_command_and_args(self):
        """Команда и аргументы разделяются пробелами."""
        self.assertEqual(parse_line("ls -l  /home"), ("ls", ["-l", "/home"]))

    def test_command_without_args(self):
        """Команда без аргументов даёт пустой список."""
        self.assertEqual(parse_line("exit"), ("exit", []))

    def test_empty_line(self):
        """Пустая строка не является командой."""
        self.assertIsNone(parse_line("   "))


class ShellStage1Test(unittest.TestCase):
    """Проверка выполнения команд оболочкой."""

    def setUp(self):
        """Создать новую оболочку для каждого теста."""
        self.shell = Shell()

    def test_title_contains_user_and_host(self):
        """Заголовок окна содержит имя пользователя и компьютера."""
        expected = f"[{self.shell.username}@{self.shell.hostname}]"
        self.assertIn(expected, window_title())

    def test_unknown_command(self):
        """Неизвестная команда — ошибка."""
        result = self.shell.execute("foo bar")
        self.assertFalse(result.ok)
        self.assertIn("команда не найдена", result.output)

    def test_exit_with_code(self):
        """exit 3 завершает эмулятор с кодом 3."""
        self.assertEqual(self.shell.execute("exit 3").exit_code, 3)

    def test_exit_bad_argument(self):
        """exit с нечисловым аргументом — ошибка."""
        self.assertFalse(self.shell.execute("exit abc").ok)

    def test_exit_too_many_args(self):
        """exit с двумя аргументами — ошибка."""
        self.assertFalse(self.shell.execute("exit 1 2").ok)


if __name__ == "__main__":
    unittest.main()
