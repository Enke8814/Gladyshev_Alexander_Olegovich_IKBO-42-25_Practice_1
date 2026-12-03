"""Параметры командной строки эмулятора."""

from __future__ import annotations

import argparse
from dataclasses import dataclass

NOT_SET = "(не задан)"


@dataclass
class Config:
    """Настройки, переданные эмулятору при запуске."""

    vfs_path: str | None = None
    script_path: str | None = None


def build_arg_parser():
    """Создать парсер параметров командной строки."""
    parser = argparse.ArgumentParser(
        prog="run.sh",
        description="Эмулятор командной оболочки UNIX-подобной ОС.",
    )
    parser.add_argument(
        "--vfs", dest="vfs_path", metavar="ПУТЬ",
        help="путь к физическому расположению VFS",
    )
    parser.add_argument(
        "--script", dest="script_path", metavar="ПУТЬ",
        help="путь к стартовому скрипту с командами эмулятора",
    )
    return parser


def parse_args(argv):
    """Разобрать список аргументов командной строки в Config."""
    namespace = build_arg_parser().parse_args(argv)
    return Config(namespace.vfs_path, namespace.script_path)


def debug_lines(config):
    """Вернуть строки отладочного вывода всех заданных параметров."""
    return [
        "[debug] параметры запуска эмулятора:",
        f"[debug]   --vfs    = {config.vfs_path or NOT_SET}",
        f"[debug]   --script = {config.script_path or NOT_SET}",
    ]
