"""Служебные команды для работы с VFS."""

from emulator.errors import ShellError


def cmd_vfs_info(shell, args):
    """Показать источник VFS и сводку по её содержимому: vfs-info."""
    if args:
        raise ShellError("vfs-info: команда не принимает аргументов")
    source = shell.vfs.source or "пустая VFS в памяти (файл не загружен)"
    dirs, files, size = shell.vfs.stats()
    return (
        f"источник VFS: {source}\n"
        f"каталогов: {dirs}, файлов: {files}, объём данных: {size} байт"
    )
