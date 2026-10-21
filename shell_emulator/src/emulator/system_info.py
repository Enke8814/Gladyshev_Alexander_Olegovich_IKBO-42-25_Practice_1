"""Получение сведений о реальной ОС, в которой запущен эмулятор."""

import getpass
import os
import socket

UNKNOWN_USER = "user"


def get_username():
    """Вернуть имя текущего пользователя ОС."""
    try:
        return getpass.getuser()
    except (KeyError, OSError):
        return os.environ.get("USER", UNKNOWN_USER)


def get_hostname():
    """Вернуть имя компьютера, на котором запущен эмулятор."""
    return socket.gethostname()


def window_title():
    """Сформировать заголовок окна вида «Эмулятор - [user@host]»."""
    return f"Эмулятор - [{get_username()}@{get_hostname()}]"
