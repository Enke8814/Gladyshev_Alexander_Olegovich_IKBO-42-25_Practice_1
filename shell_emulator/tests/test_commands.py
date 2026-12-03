"""Тесты этапа 4: команды ls, cd, cat, find на VFS deep.xml."""

import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))

from emulator.shell import Shell  # noqa: E402
from emulator.vfs import load_vfs  # noqa: E402

DEEP_VFS = os.path.join(HERE, "..", "vfs", "deep.xml")


class CommandsTestCase(unittest.TestCase):
    """Базовый класс: оболочка с VFS deep.xml."""

    def setUp(self):
        """Загрузить VFS заново для каждого теста."""
        self.shell = Shell(load_vfs(DEEP_VFS))

    def run_ok(self, line):
        """Выполнить команду, убедиться в успехе и вернуть вывод."""
        result = self.shell.execute(line)
        self.assertTrue(result.ok, result.output)
        return result.output

    def run_error(self, line):
        """Выполнить команду, убедиться в ошибке и вернуть сообщение."""
        result = self.shell.execute(line)
        self.assertFalse(result.ok, result.output)
        return result.output


class LsCdTest(CommandsTestCase):
    """Команды ls и cd."""

    def test_ls_root(self):
        """ls в корне выводит каталоги с «/» по алфавиту."""
        self.assertEqual(self.run_ok("ls"), "etc/\nhome/\ntmp/\nvar/")

    def test_ls_long(self):
        """ls -l показывает права, владельца и размер."""
        line = self.run_ok("ls -l /etc").splitlines()[0]
        self.assertTrue(line.startswith("-rw-r--r-- root"))
        self.assertTrue(line.endswith("hostname"))

    def test_ls_several_paths(self):
        """ls с несколькими путями выводит заголовки."""
        output = self.run_ok("ls /etc /tmp")
        self.assertIn("/etc:\nhostname\nhosts", output)
        self.assertIn("/tmp:", output)

    def test_ls_errors(self):
        """Несуществующий путь и неверный ключ — ошибки."""
        self.assertIn("нет такого", self.run_error("ls /nope"))
        self.assertIn("неверный ключ", self.run_error("ls -z"))

    def test_cd_and_relative_paths(self):
        """cd меняет текущий каталог, работают «..» и относительные пути."""
        self.run_ok("cd /home/student/projects")
        self.assertEqual(self.shell.cwd_path(), "/home/student/projects")
        self.run_ok("cd ../../guest")
        self.assertEqual(self.run_ok("ls"), "hello.txt")
        self.run_ok("cd")
        self.assertEqual(self.shell.cwd_path(), "/")

    def test_cd_errors(self):
        """cd в файл, в несуществующий путь, лишние аргументы — ошибки."""
        self.assertIn("не каталог", self.run_error("cd /etc/hosts"))
        self.assertIn("нет такого", self.run_error("cd /nope"))
        self.run_error("cd /etc /tmp")
        self.assertEqual(self.shell.cwd_path(), "/")


class CatFindTest(CommandsTestCase):
    """Команды cat и find."""

    def test_cat_files(self):
        """cat выводит и объединяет содержимое файлов."""
        self.assertEqual(self.run_ok("cat /etc/hostname"), "emulator")
        output = self.run_ok("cat /etc/hostname /etc/hosts")
        self.assertEqual(output.splitlines()[1], "127.0.0.1 localhost")

    def test_cat_binary(self):
        """Двоичный файл не выводится как текст."""
        self.assertIn("двоичные данные: 16 байт",
                      self.run_ok("cat /var/log/app/data.bin"))

    def test_cat_errors(self):
        """cat без аргументов, для каталога и несуществующего файла."""
        self.run_error("cat")
        self.assertIn("это каталог", self.run_error("cat /etc"))
        self.assertIn("нет такого", self.run_error("cat /etc/nope"))

    def test_find_by_name(self):
        """find -name ищет по шаблону во всём поддереве."""
        self.assertEqual(
            self.run_ok("find / -name *.txt"),
            "/home/guest/hello.txt\n/home/student/notes.txt",
        )

    def test_find_by_type_relative(self):
        """find -type d от текущего каталога выводит относительные пути."""
        self.run_ok("cd /home/student")
        self.assertEqual(
            self.run_ok("find -type d"),
            ".\n./projects\n./projects/empty\n./projects/emulator",
        )

    def test_find_errors(self):
        """Ошибки find: предикат, аргумент, тип, путь."""
        self.assertIn("неизвестный предикат", self.run_error("find / -size"))
        self.assertIn("отсутствует аргумент", self.run_error("find -name"))
        self.assertIn("неизвестный тип", self.run_error("find -type x"))
        self.assertIn("нет такого", self.run_error("find /nope"))


if __name__ == "__main__":
    unittest.main()
