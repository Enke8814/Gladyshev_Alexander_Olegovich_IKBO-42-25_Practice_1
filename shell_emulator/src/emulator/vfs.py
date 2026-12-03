"""Виртуальная файловая система (VFS) в памяти, загружаемая из XML.

Формат XML:

    <vfs owner="root">
      <dir name="home" owner="root">
        <file name="note.txt" owner="student">текст файла</file>
        <file name="logo.bin" encoding="base64">iVBORw0KGgo=</file>
      </dir>
    </vfs>

Корневой элемент <vfs> соответствует каталогу «/». Двоичные данные
хранятся в base64. После загрузки все операции выполняются только
в памяти, исходный XML-файл не изменяется.
"""

from __future__ import annotations

import base64
import binascii
import textwrap
import xml.etree.ElementTree as element_tree
from dataclasses import dataclass, field

from emulator.errors import ShellError

ROOT_TAG = "vfs"
DIR_TAG = "dir"
FILE_TAG = "file"
DEFAULT_OWNER = "root"
TEXT_ENCODING = "text"
BASE64_ENCODING = "base64"
FORBIDDEN_NAMES = ("", ".", "..")
PARENT = ".."
CURRENT = "."
SEPARATOR = "/"


class VfsError(ShellError):
    """Ошибка загрузки VFS: файл не найден или неверный формат."""


@dataclass
class VfsFile:
    """Файл VFS: имя, владелец и содержимое в байтах."""

    name: str
    owner: str = DEFAULT_OWNER
    data: bytes = b""

    @property
    def is_dir(self):
        """Файл не является каталогом."""
        return False


@dataclass
class VfsDir:
    """Каталог VFS: имя, владелец и вложенные узлы по именам."""

    name: str
    owner: str = DEFAULT_OWNER
    children: dict = field(default_factory=dict)

    @property
    def is_dir(self):
        """Узел является каталогом."""
        return True


def resolve_path(cwd, path):
    """Преобразовать путь в список имён от корня с учётом «.» и «..».

    cwd — список имён текущего каталога, path — абсолютный
    или относительный путь.
    """
    parts = [] if path.startswith(SEPARATOR) else list(cwd)
    for piece in path.split(SEPARATOR):
        if piece in ("", CURRENT):
            continue
        if piece == PARENT:
            if parts:
                parts.pop()
            continue
        parts.append(piece)
    return parts


def format_path(parts):
    """Преобразовать список имён в строку абсолютного пути."""
    return SEPARATOR + SEPARATOR.join(parts)


class Vfs:
    """Виртуальная файловая система с корневым каталогом root."""

    def __init__(self, root=None, source=None):
        """Создать VFS; без аргументов получится пустая VFS в памяти."""
        self.root = root if root is not None else VfsDir("")
        self.source = source

    def get(self, parts):
        """Вернуть узел по списку имён или None, если его нет."""
        node = self.root
        for name in parts:
            if not node.is_dir or name not in node.children:
                return None
            node = node.children[name]
        return node

    def walk(self, node=None):
        """Обойти все узлы, начиная с node (по умолчанию с корня)."""
        node = self.root if node is None else node
        yield node
        if node.is_dir:
            for child in node.children.values():
                yield from self.walk(child)

    def stats(self):
        """Вернуть (число каталогов, число файлов, объём данных в байтах)."""
        dirs = files = size = 0
        for node in self.walk():
            if node.is_dir:
                dirs += 1
            else:
                files += 1
                size += len(node.data)
        return dirs, files, size


def load_vfs(path):
    """Загрузить VFS из XML-файла; при ошибке выбросить VfsError."""
    try:
        tree = element_tree.parse(path)
    except FileNotFoundError as error:
        raise VfsError(f"файл VFS не найден: {path}") from error
    except element_tree.ParseError as error:
        raise VfsError(f"неверный формат VFS (ошибка XML): {error}") from error
    except OSError as error:
        raise VfsError(f"не удалось прочитать VFS {path}: {error}") from error
    root = tree.getroot()
    if root.tag != ROOT_TAG:
        raise VfsError(
            f"неверный формат VFS: корневой элемент должен быть <{ROOT_TAG}>,"
            f" а не <{root.tag}>"
        )
    return Vfs(_build_dir(root, ""), source=path)


def _node_name(element):
    """Прочитать и проверить атрибут name элемента."""
    name = element.get("name", "")
    if name in FORBIDDEN_NAMES or SEPARATOR in name:
        raise VfsError(
            f"неверный формат VFS: недопустимое имя «{name}» "
            f"у элемента <{element.tag}>"
        )
    return name


def _build_dir(element, name):
    """Построить каталог VFS из XML-элемента."""
    directory = VfsDir(name, element.get("owner", DEFAULT_OWNER))
    for child in element:
        node = _build_node(child)
        if node.name in directory.children:
            raise VfsError(
                f"неверный формат VFS: повторяющееся имя «{node.name}»"
            )
        directory.children[node.name] = node
    return directory


def _build_node(element):
    """Построить файл или каталог по тегу XML-элемента."""
    if element.tag == DIR_TAG:
        return _build_dir(element, _node_name(element))
    if element.tag == FILE_TAG:
        return _build_file(element)
    raise VfsError(f"неверный формат VFS: неизвестный элемент <{element.tag}>")


def _build_file(element):
    """Построить файл VFS, декодировав содержимое (текст или base64)."""
    name = _node_name(element)
    owner = element.get("owner", DEFAULT_OWNER)
    encoding = element.get("encoding", TEXT_ENCODING)
    text = element.text or ""
    if encoding == BASE64_ENCODING:
        return VfsFile(name, owner, _decode_base64(text, name))
    if encoding == TEXT_ENCODING:
        return VfsFile(name, owner, _normalize_text(text).encode("utf-8"))
    raise VfsError(
        f"неверный формат VFS: неизвестная кодировка «{encoding}» "
        f"у файла «{name}»"
    )


def _decode_base64(text, name):
    """Декодировать base64-содержимое файла."""
    try:
        return base64.b64decode("".join(text.split()), validate=True)
    except (binascii.Error, ValueError) as error:
        raise VfsError(
            f"неверный формат VFS: файл «{name}» содержит "
            f"некорректные данные base64"
        ) from error


def _normalize_text(text):
    """Убрать отступы XML у текстового содержимого файла."""
    body = textwrap.dedent(text).strip("\n")
    return body + "\n" if body else ""
