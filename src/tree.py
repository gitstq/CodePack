"""
Directory tree generator module for CodePack.
Generates clean, readable directory tree representations.
"""

import os
from typing import List, Optional, Set


class TreeGenerator:
    """Generates directory tree representations."""

    def __init__(
        self,
        project_path: str,
        exclude_dirs: Optional[Set[str]] = None,
        max_depth: int = 10,
        show_file_sizes: bool = False,
    ):
        self.project_path = project_path
        self.exclude_dirs = exclude_dirs or set()
        self.max_depth = max_depth
        self.show_file_sizes = show_file_sizes

    def generate(self, files: Optional[List[str]] = None) -> str:
        """Generate a directory tree string."""
        lines = []
        self._build_tree(self.project_path, "", True, lines, 0, files)
        return "\n".join(lines)

    def _build_tree(
        self,
        path: str,
        prefix: str,
        is_root: bool,
        lines: List[str],
        depth: int,
        target_files: Optional[List[str]] = None,
    ) -> None:
        """Recursively build the tree structure."""
        if depth > self.max_depth:
            return

        try:
            entries = sorted(os.listdir(path))
        except PermissionError:
            lines.append(f"{prefix}[Permission Denied]")
            return

        # Separate directories and files
        dirs = []
        files = []
        for entry in entries:
            full_path = os.path.join(path, entry)
            if os.path.isdir(full_path):
                if entry not in self.exclude_dirs and not entry.startswith("."):
                    dirs.append(entry)
            else:
                if target_files is None or full_path in target_files:
                    files.append((entry, full_path))

        # Sort: directories first, then files
        dirs.sort()
        files.sort(key=lambda x: x[0])

        all_entries = [(d, os.path.join(path, d), True) for d in dirs]
        all_entries.extend([(f[0], f[1], False) for f in files])

        for i, (name, full_path, is_dir) in enumerate(all_entries):
            is_last = (i == len(all_entries) - 1)

            if is_root:
                connector = ""
                child_prefix = ""
            else:
                connector = "└── " if is_last else "├── "
                child_prefix = "    " if is_last else "│   "

            if is_dir:
                lines.append(f"{prefix}{connector}📁 {name}/")
                self._build_tree(
                    full_path, prefix + child_prefix, False, lines, depth + 1, target_files
                )
            else:
                size_str = ""
                if self.show_file_sizes:
                    try:
                        size = os.path.getsize(full_path)
                        size_str = f" ({self._format_size(size)})"
                    except OSError:
                        pass
                lines.append(f"{prefix}{connector}📄 {name}{size_str}")

    @staticmethod
    def _format_size(size: int) -> str:
        """Format file size in human-readable format."""
        for unit in ["B", "KB", "MB", "GB"]:
            if size < 1024:
                return f"{size:.1f}{unit}"
            size /= 1024
        return f"{size:.1f}TB"

    def generate_simple(self, files: List[str]) -> str:
        """Generate a simple tree using relative paths."""
        lines = []
        seen_dirs: Set[str] = set()

        for filepath in files:
            rel_path = os.path.relpath(filepath, self.project_path)
            parts = rel_path.replace("\\", "/").split("/")
            indent = ""
            for j, part in enumerate(parts[:-1]):
                dir_path = "/".join(parts[:j + 1])
                if dir_path not in seen_dirs:
                    lines.append(f"{indent}📁 {part}/")
                    seen_dirs.add(dir_path)
                indent += "    "
            lines.append(f"{indent}📄 {parts[-1]}")

        return "\n".join(lines)
