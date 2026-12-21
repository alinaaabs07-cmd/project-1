"""Графический интерфейс эмулятора на Tkinter."""

import getpass
import socket
import tkinter as tk
from tkinter.scrolledtext import ScrolledText


class EmulatorGUI:
    """Окно REPL с историей команд и полем ввода."""

    def __init__(self, processor):
        self.processor = processor
        self.window = tk.Tk()
        self.window.title(f"Эмулятор - {processor.vfs.name}")
        self.window.geometry("850x550")
        self.output = ScrolledText(self.window, state="disabled", wrap="word")
        self.output.pack(fill="both", expand=True, padx=10, pady=10)
        self.entry = tk.Entry(self.window)
        self.entry.pack(fill="x", padx=10, pady=(0, 10))
        self.entry.bind("<Return>", self.on_enter)
        self.write("Эмулятор оболочки запущен. Введите help для списка команд.")
        self.entry.focus_set()

    def write(self, text):
        self.output.configure(state="normal")
        self.output.insert("end", text + "\n")
        self.output.see("end")
        self.output.configure(state="disabled")

    def prompt(self):
        return f"{getpass.getuser()}@{socket.gethostname()}:{self.processor.vfs.pwd()}$"

    def on_enter(self, _event=None):
        line = self.entry.get()
        self.entry.delete(0, "end")
        if not line.strip():
            return
        self.write(f"{self.prompt()} {line}")
        try:
            result = self.processor.execute(line)
            if result == "__EXIT__":
                self.window.destroy()
                return
            if result:
                self.write(result)
        except (ValueError, FileNotFoundError, NotADirectoryError,
                IsADirectoryError, FileExistsError) as error:
            self.write(f"Ошибка: {error}")

    def run(self):
        self.window.mainloop()
