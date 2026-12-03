"""Встроенные команды оболочки, не связанные с файловой системой."""

from emulator.errors import ExitRequested, ShellError

MAX_EXIT_ARGS = 1


def cmd_exit(shell, args):
    """Завершить работу эмулятора: exit [код].

    Код завершения должен быть целым числом, по умолчанию 0.
    """
    del shell
    if len(args) > MAX_EXIT_ARGS:
        raise ShellError("exit: слишком много аргументов")
    if not args:
        raise ExitRequested(0)
    try:
        code = int(args[0])
    except ValueError as error:
        raise ShellError(
            f"exit: {args[0]}: требуется числовой аргумент"
        ) from error
    raise ExitRequested(code)
