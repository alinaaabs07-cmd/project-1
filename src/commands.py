"""Обработка команд эмулятора."""

class CommandProcessor:
    """Выполняет команды над виртуальной файловой системой."""

    def __init__(self, vfs, config=None):
        self.vfs = vfs
        self.config = config or {}

    def execute(self, line):
        """Разбирает и выполняет одну команду."""
        parts = line.strip().split()
        if not parts:
            return ""
        command, args = parts[0], parts[1:]
        handlers = {
            "ls": self.cmd_ls, "cd": self.cmd_cd,
            "cat": self.cmd_cat, "rev": self.cmd_rev,
            "du": self.cmd_du, "mkdir": self.cmd_mkdir,
            "help": self.cmd_help, "conf-dump": self.cmd_conf_dump,
            "pwd": self.cmd_pwd, "exit": self.cmd_exit,
        }
        if command not in handlers:
            raise ValueError(f"Неизвестная команда: {command}")
        return handlers[command](args)

    def _one_path(self, args, default="."):
        if len(args) > 1:
            raise ValueError("Ожидается не более одного аргумента")
        return args[0] if args else default

    def cmd_ls(self, args):
        path = self._one_path(args)
        return "\n".join(self.vfs.list_dir(path)) or "(пусто)"

    def cmd_cd(self, args):
        self.vfs.change_dir(self._one_path(args, "/"))
        return f"Текущий каталог: {self.vfs.pwd()}"

    def cmd_cat(self, args):
        if len(args) != 1:
            raise ValueError("Использование: cat <файл>")
        return self.vfs.read_file(args[0])

    def cmd_rev(self, args):
        if len(args) != 1:
            raise ValueError("Использование: rev <файл>")
        return "\n".join(line[::-1] for line in self.vfs.read_file(args[0]).splitlines())

    def cmd_du(self, args):
        path = self._one_path(args)
        return f"{self.vfs.size(path)}\t{path}"

    def cmd_mkdir(self, args):
        if len(args) != 1:
            raise ValueError("Использование: mkdir <каталог>")
        self.vfs.make_dir(args[0])
        return f"Каталог создан: {args[0]}"

    def cmd_help(self, args):
        if args:
            raise ValueError("Команда help не принимает аргументы")
        return (
            "ls [путь]       — список элементов каталога\n"
            "cd [путь]       — сменить каталог\n"
            "cat <файл>      — вывести содержимое файла\n"
            "rev <файл>      — вывести строки файла в обратном порядке\n"
            "du [путь]       — размер файла или каталога в байтах\n"
            "mkdir <путь>    — создать каталог в памяти\n"
            "pwd             — показать текущий каталог\n"
            "conf-dump       — показать параметры запуска\n"
            "help            — справка\n"
            "exit            — завершить эмулятор"
        )

    def cmd_conf_dump(self, args):
        if args:
            raise ValueError("Команда conf-dump не принимает аргументы")
        return "\n".join(f"{key}={value}" for key, value in self.config.items())

    def cmd_pwd(self, args):
        if args:
            raise ValueError("Команда pwd не принимает аргументы")
        return self.vfs.pwd()

    def cmd_exit(self, args):
        if args:
            raise ValueError("Команда exit не принимает аргументы")
        return "__EXIT__"
