"""Графический интерфейс эмулятора на tkinter."""

import tkinter as tk
from tkinter.scrolledtext import ScrolledText

from emulator.system_info import window_title

FONT = ("DejaVu Sans Mono", 11)
BACKGROUND = "#1e1e1e"
FOREGROUND = "#d4d4d4"
ERROR_COLOR = "#f48771"
PROMPT_COLOR = "#6a9955"
WINDOW_SIZE = "860x520"
STEP_DELAY_MS = 200
INFO_COLOR = "#9cdcfe"


class EmulatorWindow:
    """Окно эмулятора: область вывода и строка ввода команд."""

    def __init__(self, root, shell):
        """Построить интерфейс и связать его с оболочкой."""
        self.root = root
        self.shell = shell
        self.exit_code = 0
        self.closed = False
        root.title(window_title())
        root.geometry(WINDOW_SIZE)
        root.configure(bg=BACKGROUND)
        self.output = self._build_output()
        self.prompt_label, self.entry = self._build_input()
        self.entry.focus_set()

    def _build_output(self):
        """Создать область вывода с прокруткой."""
        output = ScrolledText(
            self.root, font=FONT, bg=BACKGROUND, fg=FOREGROUND,
            insertbackground=FOREGROUND, state="disabled", wrap="word",
        )
        output.tag_configure("error", foreground=ERROR_COLOR)
        output.tag_configure("prompt", foreground=PROMPT_COLOR)
        output.tag_configure("info", foreground=INFO_COLOR)
        output.pack(fill="both", expand=True)
        return output

    def _build_input(self):
        """Создать строку ввода с приглашением."""
        frame = tk.Frame(self.root, bg=BACKGROUND)
        frame.pack(fill="x")
        label = tk.Label(
            frame, text=self.shell.prompt(), font=FONT,
            bg=BACKGROUND, fg=PROMPT_COLOR,
        )
        label.pack(side="left")
        entry = tk.Entry(
            frame, font=FONT, bg=BACKGROUND, fg=FOREGROUND,
            insertbackground=FOREGROUND, relief="flat",
        )
        entry.pack(side="left", fill="x", expand=True)
        entry.bind("<Return>", self.on_enter)
        return label, entry

    def write(self, text, tag=None):
        """Добавить текст в область вывода."""
        self.output.configure(state="normal")
        self.output.insert("end", text, tag)
        self.output.configure(state="disabled")
        self.output.see("end")

    def on_enter(self, event=None):
        """Обработать нажатие Enter в строке ввода."""
        del event
        line = self.entry.get()
        self.entry.delete(0, "end")
        self.run_line(line)

    def run_line(self, line):
        """Выполнить строку так, будто её ввёл пользователь.

        Возвращает True, если команда завершилась без ошибки.
        """
        self.write(self.shell.prompt(), "prompt")
        self.write(line + "\n")
        result = self.shell.execute(line)
        if result.output:
            tag = None if result.ok else "error"
            self.write(result.output + "\n", tag)
        if result.exit_code is not None:
            self.close(result.exit_code)
            return True
        self.prompt_label.configure(text=self.shell.prompt())
        return result.ok

    def show_lines(self, lines, tag=None):
        """Вывести список служебных строк."""
        for line in lines:
            self.write(line + "\n", tag)

    def start_script(self, commands):
        """Запустить пошаговое выполнение стартового скрипта.

        Каждая команда отображается вместе с приглашением, как при ручном
        вводе. Выполнение останавливается на первой ошибке.
        """
        self.entry.configure(state="disabled")
        self.write("[script] выполнение стартового скрипта\n", "info")
        self.root.after(STEP_DELAY_MS, self._script_step, commands, 0)

    def _script_step(self, commands, index):
        """Выполнить одну команду скрипта и запланировать следующую."""
        if self.closed:
            return
        if index >= len(commands):
            self._finish_script("стартовый скрипт выполнен", "info")
            return
        number, line = commands[index]
        if not self.run_line(line):
            self._finish_script(
                f"выполнение прервано: ошибка в строке {number}", "error"
            )
            return
        if not self.closed:
            self.root.after(
                STEP_DELAY_MS, self._script_step, commands, index + 1
            )

    def _finish_script(self, message, tag):
        """Сообщить о завершении скрипта и вернуть управление пользователю."""
        self.write(f"[script] {message}\n", tag)
        self.entry.configure(state="normal")
        self.entry.focus_set()

    def close(self, code=0):
        """Закрыть окно эмулятора с указанным кодом завершения."""
        self.exit_code = code
        self.closed = True
        self.root.destroy()


def run_app(startup):
    """Создать окно, запустить цикл событий и вернуть код завершения.

    startup — объект Startup с оболочкой, сообщениями и скриптом.
    """
    root = tk.Tk()
    window = EmulatorWindow(root, startup.shell)
    window.show_lines(startup.info, "info")
    window.show_lines(startup.errors, "error")
    if startup.script:
        window.start_script(startup.script)
    root.mainloop()
    return window.exit_code
