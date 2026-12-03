"""Загрузка стартового скрипта с командами эмулятора."""

from emulator.errors import ShellError

COMMENT_PREFIX = "#"


def load_script(path):
    """Прочитать скрипт и вернуть список пар (номер строки, команда).

    Пустые строки и комментарии (начинаются с #) пропускаются.
    Если файл не удаётся прочитать, выбрасывается ShellError.
    """
    try:
        with open(path, encoding="utf-8") as file:
            lines = file.read().splitlines()
    except FileNotFoundError as error:
        raise ShellError(
            f"стартовый скрипт не найден: {path}"
        ) from error
    except (OSError, UnicodeDecodeError) as error:
        raise ShellError(
            f"не удалось прочитать стартовый скрипт {path}: {error}"
        ) from error
    return [
        (number, line.strip())
        for number, line in enumerate(lines, start=1)
        if line.strip() and not line.strip().startswith(COMMENT_PREFIX)
    ]
