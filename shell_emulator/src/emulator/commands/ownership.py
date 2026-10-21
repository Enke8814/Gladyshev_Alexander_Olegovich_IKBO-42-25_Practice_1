"""Команды, изменяющие состояние VFS (только в памяти): chown."""

import re

from emulator.commands.common import lookup, split_options
from emulator.errors import ShellError

NAME = r"[A-Za-z_][A-Za-z0-9_.-]*"
OWNER_PATTERN = re.compile(rf"{NAME}(:{NAME})?")
MIN_CHOWN_OPERANDS = 2


def cmd_chown(shell, args):
    """Сменить владельца: chown [-R] владелец[:группа] путь [путь ...].

    Ключ -R меняет владельца рекурсивно для всего содержимого каталога.
    Сначала проверяются все пути, и только потом вносятся изменения,
    поэтому при ошибке VFS не меняется. Изменения выполняются только
    в памяти, исходный XML-файл VFS остаётся прежним.
    """
    options, operands = split_options("chown", args, "R")
    if len(operands) < MIN_CHOWN_OPERANDS:
        missing = "файл" if operands else "владелец и файл"
        raise ShellError(f"chown: пропущен операнд ({missing})")
    owner, paths = operands[0], operands[1:]
    if not OWNER_PATTERN.fullmatch(owner):
        raise ShellError(f"chown: неверный владелец: «{owner}»")
    nodes = [lookup(shell, "chown", path)[1] for path in paths]
    for node in nodes:
        targets = shell.vfs.walk(node) if "R" in options else [node]
        for target in targets:
            target.owner = owner
    return ""
