"""Виртуальная файловая система, загружаемая из XML и хранящаяся в памяти."""

from dataclasses import dataclass, field
from pathlib import PurePosixPath
import base64
import xml.etree.ElementTree as ET


@dataclass
class Node:
    name: str
    is_dir: bool
    content: bytes = b""
    children: dict = field(default_factory=dict)


class VirtualFileSystem:
    """Работа с деревом каталогов и файлов в оперативной памяти."""

    def __init__(self, name="default"):
        self.name = name
        self.root = Node("/", True)
        self.cwd = "/"

    @classmethod
    def from_xml(cls, path):
        """Загружает VFS из XML; исходный файл не распаковывается."""
        try:
            tree = ET.parse(path)
        except FileNotFoundError as exc:
            raise ValueError(f"Файл VFS не найден: {path}") from exc
        except ET.ParseError as exc:
            raise ValueError("Некорректный XML-файл VFS") from exc
        element = tree.getroot()
        if element.tag != "vfs":
            raise ValueError("Корневой XML-элемент должен быть <vfs>")
        instance = cls(element.get("name", "unnamed"))
        instance._load_children(instance.root, element)
        return instance

    def _load_children(self, parent, element):
        for item in element:
            if item.tag == "directory":
                name = item.get("name")
                if not name:
                    raise ValueError("У каталога отсутствует атрибут name")
                node = Node(name, True)
                parent.children[name] = node
                self._load_children(node, item)
            elif item.tag == "file":
                name = item.get("name")
                if not name:
                    raise ValueError("У файла отсутствует атрибут name")
                data = item.text or ""
                if item.get("encoding") == "base64":
                    try:
                        content = base64.b64decode(data, validate=True)
                    except ValueError as exc:
                        raise ValueError(f"Некорректные base64-данные: {name}") from exc
                else:
                    content = data.encode("utf-8")
                parent.children[name] = Node(name, False, content)
            else:
                raise ValueError(f"Неизвестный XML-элемент: {item.tag}")

    def _parts(self, path):
        raw = path if path.startswith("/") else f"{self.cwd}/{path}"
        parts = []
        for part in PurePosixPath(raw).parts:
            if part in ("/", ".", ""):
                continue
            if part == "..":
                if parts:
                    parts.pop()
            else:
                parts.append(part)
        return parts

    def _resolve(self, path):
        node = self.root
        for part in self._parts(path):
            if not node.is_dir or part not in node.children:
                raise FileNotFoundError(f"Путь не найден: {path}")
            node = node.children[part]
        return node

    def pwd(self):
        """Возвращает текущий виртуальный каталог."""
        return self.cwd

    def change_dir(self, path):
        """Меняет текущий каталог."""
        target = self._resolve(path or "/")
        if not target.is_dir:
            raise NotADirectoryError(f"Это не каталог: {path}")
        parts = self._parts(path or "/")
        self.cwd = "/" + "/".join(parts) if parts else "/"

    def list_dir(self, path="."):
        """Возвращает имена элементов каталога."""
        target = self._resolve(path)
        if not target.is_dir:
            raise NotADirectoryError(f"Это не каталог: {path}")
        return sorted(target.children)

    def read_file(self, path):
        """Возвращает содержимое файла в виде текста UTF-8."""
        target = self._resolve(path)
        if target.is_dir:
            raise IsADirectoryError(f"Это каталог: {path}")
        return target.content.decode("utf-8", errors="replace")

    def size(self, path="."):
        """Считает размер файла или всех файлов внутри каталога в байтах."""
        target = self._resolve(path)
        if not target.is_dir:
            return len(target.content)
        return sum(self.size_node(child) for child in target.children.values())

    def size_node(self, node):
        if not node.is_dir:
            return len(node.content)
        return sum(self.size_node(child) for child in node.children.values())

    def make_dir(self, path):
        """Создаёт каталог только в оперативном представлении VFS."""
        parts = self._parts(path)
        if not parts:
            raise FileExistsError("Корневой каталог уже существует")
        parent_path = "/" + "/".join(parts[:-1])
        parent = self._resolve(parent_path)
        if not parent.is_dir:
            raise NotADirectoryError(parent_path)
        name = parts[-1]
        if name in parent.children:
            raise FileExistsError(f"Элемент уже существует: {path}")
        parent.children[name] = Node(name, True)
