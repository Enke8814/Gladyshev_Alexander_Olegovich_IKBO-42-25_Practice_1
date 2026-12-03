"""Подготовка эмулятора к запуску по параметрам командной строки."""

from dataclasses import dataclass, field

from emulator.config import debug_lines
from emulator.errors import ShellError
from emulator.script import load_script
from emulator.shell import Shell


@dataclass
class Startup:
    """Всё, что нужно окну эмулятора при запуске."""

    shell: Shell
    info: list = field(default_factory=list)
    errors: list = field(default_factory=list)
    script: list = field(default_factory=list)


def prepare_startup(config):
    """Создать оболочку, загрузить скрипт и собрать сообщения запуска."""
    startup = Startup(Shell(), info=debug_lines(config))
    if config.script_path:
        try:
            startup.script = load_script(config.script_path)
        except ShellError as error:
            startup.errors.append(f"ошибка: {error}")
    return startup
