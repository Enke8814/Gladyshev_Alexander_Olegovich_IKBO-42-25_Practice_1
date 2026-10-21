"""Команды для работы с файлами VFS: cat и find."""

from fnmatch import fnmatchcase

from emulator.commands.common import lookup
from emulator.errors import ShellError
from emulator.vfs import SEPARATOR

NUL_BYTE = b"\x00"
NAME_OPTION = "-name"
TYPE_OPTION = "-type"
FIND_OPTIONS = (NAME_OPTION, TYPE_OPTION)
FILE_TYPES = ("f", "d")
DIR_TYPE = "d"
CURRENT_DIR = "."


def file_text(node):
    """Вернуть содержимое файла как текст или пометку о двоичных данных."""
    if NUL_BYTE not in node.data:
        try:
            return node.data.decode("utf-8")
        except UnicodeDecodeError:
            pass
    return f"[двоичные данные: {len(node.data)} байт]\n"


def cmd_cat(shell, args):
    """Вывести содержимое файлов: cat файл [файл ...]."""
    if not args:
        raise ShellError("cat: не указан файл")
    chunks = []
    for path in args:
        _, node = lookup(shell, "cat", path)
        if node.is_dir:
            raise ShellError(f"cat: {path}: это каталог")
        chunks.append(file_text(node))
    return "".join(chunks).rstrip("\n")


def parse_find_args(args):
    """Разобрать аргументы find: [путь] [-name шаблон] [-type f|d]."""
    start = CURRENT_DIR
    if args and not args[0].startswith("-"):
        start, args = args[0], args[1:]
    criteria = {}
    for index in range(0, len(args), 2):
        option = args[index]
        if option not in FIND_OPTIONS:
            raise ShellError(f"find: неизвестный предикат «{option}»")
        if index + 1 >= len(args):
            raise ShellError(f"find: отсутствует аргумент для «{option}»")
        criteria[option] = args[index + 1]
    if criteria.get(TYPE_OPTION, DIR_TYPE) not in FILE_TYPES:
        raise ShellError(
            f"find: неизвестный тип «{criteria[TYPE_OPTION]}» (нужен f или d)"
        )
    return start, criteria


def walk_with_paths(node, path):
    """Обойти поддерево, выдавая пары (путь для вывода, узел)."""
    yield path, node
    if not node.is_dir:
        return
    base = path if path.endswith(SEPARATOR) else path + SEPARATOR
    for name in sorted(node.children):
        yield from walk_with_paths(node.children[name], base + name)


def matches(node, criteria):
    """Проверить, подходит ли узел под условия -name и -type."""
    pattern = criteria.get(NAME_OPTION)
    if pattern is not None and not fnmatchcase(node.name, pattern):
        return False
    kind = criteria.get(TYPE_OPTION)
    if kind is None:
        return True
    return node.is_dir == (kind == DIR_TYPE)


def cmd_find(shell, args):
    """Найти файлы и каталоги: find [путь] [-name шаблон] [-type f|d]."""
    start, criteria = parse_find_args(args)
    _, node = lookup(shell, "find", start)
    return "\n".join(
        path for path, item in walk_with_paths(node, start)
        if matches(item, criteria)
    )
