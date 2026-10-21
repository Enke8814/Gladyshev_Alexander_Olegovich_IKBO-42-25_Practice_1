"""Тесты команд-заглушек ls и cd (этап 1)."""

import os
import sys
import unittest

sys.path.insert(
    0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src")
)

from emulator.shell import Shell  # noqa: E402


class StubCommandsTest(unittest.TestCase):
    """Заглушки выводят своё имя и аргументы."""

    def setUp(self):
        """Создать новую оболочку для каждого теста."""
        self.shell = Shell()

    def test_ls_prints_name_and_args(self):
        """ls выводит имя и аргументы."""
        result = self.shell.execute("ls -l /home")
        self.assertTrue(result.ok)
        self.assertIn("ls", result.output)
        self.assertIn("-l /home", result.output)

    def test_cd_without_args(self):
        """cd без аргументов допустим."""
        self.assertTrue(self.shell.execute("cd").ok)

    def test_cd_too_many_args(self):
        """cd с двумя аргументами — ошибка."""
        result = self.shell.execute("cd a b")
        self.assertFalse(result.ok)
        self.assertIn("слишком много аргументов", result.output)


if __name__ == "__main__":
    unittest.main()
