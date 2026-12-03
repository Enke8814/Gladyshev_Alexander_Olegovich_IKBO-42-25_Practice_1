"""Команды навигации по VFS: ls и cd."""

from emulator.commands.common import lookup, split_options
from emulator.errors import ShellError
from emulator.vfs import SEPARATOR

MAX_CD_ARGS = 1
DIR_SIZE = 4096
DIR_MODE = "drwxr-xr-x"
FILE_MODE = "-rw-r--r--"
OWNER_WIDTH = 10
SIZE_WIDTH = 8
CURRENT_DIR = "."
SINGLE_PATH = 1


def format_entry(node, long_format):
    """Сформировать строку ls для одного узла."""
    name = node.name + SEPARATOR if node.is_dir else node.name
    if not long_format:
        return name
    mode = DIR_MODE if node.is_dir else FILE_MODE
    size = DIR_SIZE if node.is_dir else len(node.data)
    return (
        f"{mode} {node.owner:<{OWNER_WIDTH}} {size:>{SIZE_WIDTH}} {name}"
    )


def list_path(shell, path, long_format, with_header):
    """Вывести содержимое каталога или сведения о файле для ls."""
    _, node = lookup(shell, "ls", path)
    if not node.is_dir:
        return format_entry(node, long_format)
    children = sorted(node.children.values(), key=lambda child: child.name)
    body = "\n".join(format_entry(child, long_format) for child in children)
    return f"{path}:\n{body}" if with_header else body


def cmd_ls(shell, args):
    """Показать содержимое каталогов: ls [-l] [путь ...].

    Без пути выводится текущий каталог. Ключ -l включает подробный
    формат: права, владелец, размер, имя. Каталоги отмечаются «/».
    """
    options, paths = split_options("ls", args, "l")
    long_format = "l" in options
    paths = paths or [CURRENT_DIR]
    with_header = len(paths) > SINGLE_PATH
    blocks = [list_path(shell, path, long_format, with_header)
              for path in paths]
    return "\n\n".join(blocks)


def cmd_cd(shell, args):
    """Сменить текущий каталог: cd [путь].

    Без аргумента выполняется переход в корень VFS «/».
    """
    if len(args) > MAX_CD_ARGS:
        raise ShellError("cd: слишком много аргументов")
    target = args[0] if args else SEPARATOR
    parts, node = lookup(shell, "cd", target)
    if not node.is_dir:
        raise ShellError(f"cd: {target}: это не каталог")
    shell.cwd = parts
    return ""
