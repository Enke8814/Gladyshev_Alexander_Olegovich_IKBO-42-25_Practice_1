"""Общие функции для команд, работающих с VFS."""

from emulator.errors import ShellError
from emulator.vfs import resolve_path

OPTION_PREFIX = "-"


def lookup(shell, command, path):
    """Найти узел VFS по пути относительно текущего каталога.

    Возвращает (список имён от корня, узел). Если узла нет,
    выбрасывает ShellError с сообщением в стиле UNIX.
    """
    parts = resolve_path(shell.cwd, path)
    node = shell.vfs.get(parts)
    if node is None:
        raise ShellError(f"{command}: {path}: нет такого файла или каталога")
    return parts, node


def split_options(command, args, allowed):
    """Отделить односимвольные ключи (например, -l) от операндов.

    allowed — строка допустимых ключей. Возвращает (множество ключей,
    список операндов).
    """
    options = set()
    operands = []
    for arg in args:
        if not arg.startswith(OPTION_PREFIX) or arg == OPTION_PREFIX:
            operands.append(arg)
            continue
        for letter in arg[1:]:
            if letter not in allowed:
                raise ShellError(f"{command}: неверный ключ -- «{letter}»")
            options.add(letter)
    return options, operands
