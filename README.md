# Эмулятор командной оболочки — вариант №4

Практическая работа по дисциплине «Конфигурационное управление».
Реализация: Python 3, стандартная библиотека, графический интерфейс Tkinter.

## Возможности

- GUI-интерфейс REPL; заголовок окна содержит имя виртуальной файловой системы.
- Команды `ls` и `cd` для навигации по VFS.
- Параметры запуска `--vfs` и `--script`.
- Стартовый скрипт: пустые строки и комментарии `#` пропускаются;
  ошибочные команды выводят сообщение и не останавливают выполнение.
- Команда `conf-dump` выводит параметры запуска в формате ключ-значение.
- Загрузка VFS из XML. Файлы и каталоги хранятся в оперативной памяти;
  содержимое исходного XML не распаковывается.
- Команды `cat`, `rev`, `du`, `mkdir`, `help`, `pwd`, `exit`.

## Структура проекта

```text
variant4_shell_emulator/
├── data/
│   ├── vfs.xml
│   ├── vfs_minimal.xml
│   └── vfs_multiple.xml
├── scripts/
│   ├── startup.txt
│   ├── test_default.bat
│   └── test_default.sh
├── src/
│   ├── commands.py
│   ├── gui.py
│   ├── main.py
│   └── vfs.py
├── tests/
│   └── test_vfs.py
├── .gitignore
├── README.md
├── run.bat
└── run.sh
```

## Требования

- Python 3.10 или новее.
- Tkinter (обычно входит в стандартную поставку Python).

Внешние Python-пакеты устанавливать не требуется.

Для проверки разных структур VFS подготовлены отдельные скрипты `scripts/test_minimal`, `scripts/test_multiple` и `scripts/test_deep` (для Windows — `.bat`, для Linux/macOS — `.sh`).

## Запуск в PyCharm

1. Распакуйте проект и откройте папку `variant4_shell_emulator` в PyCharm.
2. Убедитесь, что выбран интерпретатор Python 3.10+.
3. Откройте `src/main.py` и запустите файл.

Либо в терминале из корневой папки проекта выполните:

```bash
python src/main.py
```

С указанием файлов конфигурации:

```bash
python src/main.py --vfs data/vfs.xml --script scripts/startup.txt
```

В Windows можно запустить `run.bat`, в Linux/macOS — `sh run.sh`.

## Параметры командной строки

| Параметр | Назначение | Значение по умолчанию |
|---|---|---|
| `--vfs` | Путь к XML-файлу виртуальной файловой системы | `data/vfs.xml` |
| `--script` | Путь к стартовому скрипту | Не задан |

При ошибке загрузки XML или отсутствии файла программа выводит сообщение и завершает запуск с кодом ошибки.

## Команды эмулятора

| Команда | Пример | Назначение |
|---|---|---|
| `ls [путь]` | `ls /home` | Вывести элементы каталога |
| `cd [путь]` | `cd /home/student` | Перейти в каталог |
| `cat <файл>` | `cat /welcome.txt` | Вывести содержимое файла |
| `rev <файл>` | `rev /welcome.txt` | Вывести строки в обратном порядке |
| `du [путь]` | `du /home` | Посчитать размер в байтах |
| `mkdir <путь>` | `mkdir /home/new` | Создать каталог в памяти |
| `pwd` | `pwd` | Показать текущий каталог |
| `conf-dump` | `conf-dump` | Вывести параметры запуска |
| `help` | `help` | Показать справку |
| `exit` | `exit` | Закрыть эмулятор |

Пути могут быть абсолютными (`/home/student`) и относительными (`projects`).
Переход `cd ..` возвращает на уровень выше.

## Формат XML

Корневой элемент — `vfs`, атрибут `name` задаёт имя VFS.
Внутри допускаются элементы `directory` и `file`.
Для двоичного содержимого файла предусмотрен атрибут `encoding="base64"`.

Пример:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<vfs name="example">
  <directory name="docs">
    <file name="note.txt">Текст файла</file>
  </directory>
</vfs>
```

## Тестирование

Из корневой папки проекта:

```bash
python -m unittest discover -s tests -v
```

## Этапы разработки и коммиты

Рекомендуемые отдельные коммиты по этапам практической работы:

```text
feat(stage-1): add graphical REPL prototype
feat(stage-2): add startup script and configuration
feat(stage-3): load virtual filesystem from XML
feat(stage-4): implement ls cd cat rev and du
feat(stage-5): add mkdir and help commands
docs: complete project documentation
test: add VFS and command tests
```

Каждый этап следует фиксировать отдельным коммитом после проверки его работы.
