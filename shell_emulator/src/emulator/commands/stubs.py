"""Команды-заглушки: выводят своё имя и полученные аргументы."""

from emulator.errors import ShellError

MAX_CD_ARGS = 1


def stub_output(name, args):
    """Сформировать вывод заглушки: имя команды и её аргументы."""
    shown = " ".join(args) if args else "(нет аргументов)"
    return f"[заглушка] команда: {name}, аргументы: {shown}"


def cmd_ls(shell, args):
    """Заглушка команды ls."""
    del shell
    return stub_output("ls", args)


def cmd_cd(shell, args):
    """Заглушка команды cd: принимает не более одного аргумента."""
    del shell
    if len(args) > MAX_CD_ARGS:
        raise ShellError("cd: слишком много аргументов")
    return stub_output("cd", args)
