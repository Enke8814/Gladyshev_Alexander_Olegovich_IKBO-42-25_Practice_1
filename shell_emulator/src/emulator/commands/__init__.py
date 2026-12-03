"""Реестр команд эмулятора.

Каждая команда — функция вида handler(shell, args) -> str, которая
возвращает текст вывода или выбрасывает ShellError при ошибке.
"""

from emulator.commands.builtins import cmd_exit
from emulator.commands.files import cmd_cat, cmd_find
from emulator.commands.navigation import cmd_cd, cmd_ls
from emulator.commands.ownership import cmd_chown
from emulator.commands.service import cmd_vfs_info


def build_registry():
    """Вернуть словарь «имя команды -> обработчик»."""
    return {
        "ls": cmd_ls,
        "cd": cmd_cd,
        "cat": cmd_cat,
        "find": cmd_find,
        "chown": cmd_chown,
        "exit": cmd_exit,
        "vfs-info": cmd_vfs_info,
    }
