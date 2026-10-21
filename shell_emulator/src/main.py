"""Точка входа эмулятора командной оболочки."""

import sys

from emulator.app import prepare_startup
from emulator.config import parse_args
from emulator.gui import run_app


def main(argv):
    """Разобрать параметры, вывести отладку и запустить эмулятор."""
    startup = prepare_startup(parse_args(argv))
    for line in startup.info:
        print(line)
    for line in startup.errors:
        print(line, file=sys.stderr)
    return run_app(startup)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
