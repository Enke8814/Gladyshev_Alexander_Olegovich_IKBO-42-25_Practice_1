"""Точка входа эмулятора командной оболочки."""

import sys

from emulator.gui import run_app
from emulator.shell import Shell


def main():
    """Запустить эмулятор и вернуть код завершения."""
    return run_app(Shell())


if __name__ == "__main__":
    sys.exit(main())
