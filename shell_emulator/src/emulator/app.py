"""Подготовка эмулятора к запуску по параметрам командной строки."""

from dataclasses import dataclass, field

from emulator.config import debug_lines
from emulator.errors import ShellError
from emulator.script import load_script
from emulator.shell import Shell
from emulator.vfs import VfsError, load_vfs


@dataclass
class Startup:
    """Всё, что нужно окну эмулятора при запуске."""

    shell: Shell
    info: list = field(default_factory=list)
    errors: list = field(default_factory=list)
    script: list = field(default_factory=list)


def prepare_startup(config):
    """Загрузить VFS и скрипт, создать оболочку, собрать сообщения."""
    startup = Startup(Shell(), info=debug_lines(config))
    if config.vfs_path:
        try:
            startup.shell = Shell(load_vfs(config.vfs_path))
            startup.info.append(f"[vfs] загружена VFS: {config.vfs_path}")
        except VfsError as error:
            startup.errors.append(f"ошибка загрузки VFS: {error}")
            startup.errors.append("используется пустая VFS в памяти")
    if config.script_path:
        try:
            startup.script = load_script(config.script_path)
        except ShellError as error:
            startup.errors.append(f"ошибка: {error}")
    return startup
