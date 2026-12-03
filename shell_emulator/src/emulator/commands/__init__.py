"""Реестр команд эмулятора.

Каждая команда — функция вида handler(shell, args) -> str, которая
возвращает текст вывода или выбрасывает ShellError при ошибке.
"""

from emulator.commands.builtins import cmd_exit
from emulator.commands.service import cmd_vfs_info
from emulator.commands.stubs import cmd_cd, cmd_ls


def build_registry():
    """Вернуть словарь «имя команды -> обработчик»."""
    return {
        "ls": cmd_ls,
        "cd": cmd_cd,
        "exit": cmd_exit,
        "vfs-info": cmd_vfs_info,
    }
