"""Точка входа в эмулятор командной оболочки."""

import argparse
from pathlib import Path
import sys

from commands import CommandProcessor
from gui import EmulatorGUI
from vfs import VirtualFileSystem


def parse_arguments():
    parser = argparse.ArgumentParser(description="Эмулятор командной оболочки, вариант 4")
    parser.add_argument("--vfs", default="data/vfs.xml", help="Путь к XML-файлу VFS")
    parser.add_argument("--script", help="Путь к стартовому скрипту")
    return parser.parse_args()


def run_startup_script(processor, script_path):
    """Выполняет команды скрипта; ошибочные строки пропускаются."""
    path = Path(script_path)
    if not path.is_file():
        raise ValueError(f"Стартовый скрипт не найден: {script_path}")
    for number, raw_line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        print(f"$ {line}")
        try:
            result = processor.execute(line)
            if result and result != "__EXIT__":
                print(result)
        except Exception as error:
            print(f"Ошибка в строке {number}: {error}")


def main():
    args = parse_arguments()
    config = {
        "vfs": str(Path(args.vfs)),
        "script": args.script or "",
    }
    try:
        vfs = VirtualFileSystem.from_xml(args.vfs)
        processor = CommandProcessor(vfs, config)
        if args.script:
            run_startup_script(processor, args.script)
        EmulatorGUI(processor).run()
    except (ValueError, OSError) as error:
        print(f"Ошибка запуска: {error}", file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
