"""Read-only access to the configured document hierarchy."""

from __future__ import annotations

import os
import re
import stat
import unicodedata
from contextlib import ExitStack, contextmanager
from dataclasses import dataclass


NO_FOLLOW_ACCESS = (
    hasattr(os, "O_NOFOLLOW")
    and os.open in os.supports_dir_fd
    and os.scandir in os.supports_fd
)
ENCODED_OCTET = re.compile(r"%[0-9a-fA-F]{2}")
NUMBERED_FOLDER = re.compile(r"^[0-9]{3}_(?=.)")


class ScanLimitExceeded(Exception):
    """The directory entry or depth budget was exhausted."""


class FileLimitExceeded(Exception):
    """A Markdown source exceeds the read budget."""


@dataclass(frozen=True)
class TreeEntry:
    path: tuple[str, ...]
    children: list[TreeEntry] | None = None

    @property
    def label(self):
        return self.path[-1] if self.children is None else folder_label(self.path[-1])


def folder_label(name):
    return NUMBERED_FOLDER.sub("", name)


def is_markdown(name):
    return name.lower().endswith((".md", ".markdown"))


def visible_name(name):
    """One physical path component, usable in both listings and direct requests."""
    if not name or name.startswith(".") or "/" in name or "\\" in name:
        return False
    if ENCODED_OCTET.search(name) or any(
        unicodedata.category(char) in {"Cc", "Cs"} for char in name
    ):
        return False
    if os.name == "nt" and (":" in name or name.endswith((" ", "."))):
        return False
    return True


def is_reparse_point(info):
    return bool(getattr(info, "st_file_attributes", 0) & stat.FILE_ATTRIBUTE_REPARSE_POINT)


def sort_key(name):
    return name.casefold(), name


class Repository:
    def __init__(self, root, *, max_entries, max_depth, max_file_bytes):
        self.root = root
        self.max_entries = max_entries
        self.max_depth = max_depth
        self.max_file_bytes = max_file_bytes

    @contextmanager
    def _directory(self, parent, name=None):
        if NO_FOLLOW_ACCESS:
            flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
            fd = os.open(parent, flags) if name is None else os.open(name, flags, dir_fd=parent)
            try:
                yield fd
            finally:
                os.close(fd)
            return

        path = parent if name is None else parent / name
        info = path.lstat()
        if not stat.S_ISDIR(info.st_mode) or is_reparse_point(info):
            raise FileNotFoundError
        resolved = path.resolve(strict=True)
        if resolved != path or resolved.name != path.name:
            raise FileNotFoundError
        yield path

    def _entries(self, directory, budget):
        with os.scandir(directory) as entries:
            for entry in entries:
                if next(budget, None) is None:
                    raise ScanLimitExceeded("The directory scan exceeds the entry limit.")
                if not visible_name(entry.name) or entry.is_symlink():
                    continue
                if os.name == "nt" and is_reparse_point(entry.stat(follow_symlinks=False)):
                    continue
                yield entry

    def projects(self):
        with self._directory(self.root) as directory:
            return sorted(
                (
                    entry.name
                    for entry in self._entries(directory, iter(range(self.max_entries)))
                    if entry.is_dir(follow_symlinks=False)
                ),
                key=sort_key,
            )

    def tree(self, project):
        if not visible_name(project):
            raise FileNotFoundError
        budget = iter(range(self.max_entries))
        with self._directory(self.root) as root, self._directory(root, project) as directory:
            return self._tree(directory, (), budget)

    def _tree(self, directory, path, budget):
        nodes = []
        for entry in self._entries(directory, budget):
            child_path = (*path, entry.name)
            if entry.is_dir(follow_symlinks=False):
                if len(child_path) > self.max_depth:
                    raise ScanLimitExceeded("The directory tree exceeds the depth limit.")
                with self._directory(directory, entry.name) as child:
                    children = self._tree(child, child_path, budget)
                if children:
                    nodes.append(TreeEntry(child_path, children))
            elif is_markdown(entry.name) and entry.is_file(follow_symlinks=False):
                nodes.append(TreeEntry(child_path))
        return sorted(nodes, key=lambda node: (node.children is None, sort_key(node.path[-1])))

    def read(self, project, parts):
        if not parts or not all(visible_name(name) for name in (project, *parts)):
            raise FileNotFoundError
        if not is_markdown(parts[-1]):
            raise FileNotFoundError
        if len(parts) - 1 > self.max_depth:
            raise ScanLimitExceeded("The document path exceeds the depth limit.")

        with ExitStack() as stack:
            directory = stack.enter_context(self._directory(self.root))
            for name in (project, *parts[:-1]):
                directory = stack.enter_context(self._directory(directory, name))
            name = parts[-1]
            if NO_FOLLOW_ACCESS:
                info = os.stat(name, dir_fd=directory, follow_symlinks=False)
                if not stat.S_ISREG(info.st_mode):
                    raise FileNotFoundError
                flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
                fd = os.open(name, flags, dir_fd=directory)
                source = stack.enter_context(os.fdopen(fd, "rb"))
            else:
                path = directory / name
                info = path.lstat()
                if not stat.S_ISREG(info.st_mode) or is_reparse_point(info):
                    raise FileNotFoundError
                resolved = path.resolve(strict=True)
                if resolved != path or resolved.name != name:
                    raise FileNotFoundError
                source = stack.enter_context(path.open("rb"))

            info = os.fstat(source.fileno())
            if not stat.S_ISREG(info.st_mode):
                raise FileNotFoundError
            if info.st_size > self.max_file_bytes:
                raise FileLimitExceeded
            data = source.read(self.max_file_bytes + 1)
            if len(data) > self.max_file_bytes:
                raise FileLimitExceeded
        return data.decode("utf-8-sig")
