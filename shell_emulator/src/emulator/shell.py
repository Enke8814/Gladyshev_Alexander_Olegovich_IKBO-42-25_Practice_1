"""Ядро эмулятора: разбор и выполнение команд без привязки к GUI."""

from __future__ import annotations

from dataclasses import dataclass

from emulator.commands import build_registry
from emulator.errors import ExitRequested, ShellError
from emulator.parser import parse_line
from emulator.system_info import get_hostname, get_username
from emulator.vfs import Vfs, format_path


@dataclass
class CommandResult:
    """Результат выполнения одной строки ввода."""

    output: str = ""
    ok: bool = True
    exit_code: int | None = None


class Shell:
    """Командная оболочка: хранит состояние и выполняет команды."""

    def __init__(self, vfs=None):
        """Создать оболочку; без VFS используется пустая VFS в памяти."""
        self.commands = build_registry()
        self.username = get_username()
        self.hostname = get_hostname()
        self.vfs = vfs if vfs is not None else Vfs()
        self.cwd = []

    def cwd_path(self):
        """Вернуть текущий каталог VFS в виде строки."""
        return format_path(self.cwd)

    def prompt(self):
        """Вернуть приглашение командной строки."""
        return f"{self.username}@{self.hostname}:{self.cwd_path()}$ "

    def execute(self, line):
        """Выполнить строку ввода и вернуть CommandResult."""
        parsed = parse_line(line)
        if parsed is None:
            return CommandResult()
        name, args = parsed
        handler = self.commands.get(name)
        if handler is None:
            return CommandResult(f"{name}: команда не найдена", ok=False)
        try:
            return CommandResult(handler(self, args))
        except ShellError as error:
            return CommandResult(str(error), ok=False)
        except ExitRequested as request:
            return CommandResult(exit_code=request.code)
