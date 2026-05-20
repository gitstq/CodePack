"""
File filtering module for CodePack.
Intelligently filters files to include only relevant source code.
"""

import os
from typing import Set, List, Optional, Callable
from dataclasses import dataclass, field


# Default directories to exclude
DEFAULT_EXCLUDE_DIRS: Set[str] = {
    "__pycache__", ".git", ".svn", ".hg", ".idea", ".vscode",
    "node_modules", "venv", ".venv", "env", ".env", "virtualenv",
    ".tox", ".mypy_cache", ".pytest_cache", ".ruff_cache",
    "dist", "build", ".eggs", "*.egg-info", ".eggs",
    ".next", ".nuxt", ".svelte-kit", ".output", ".vercel",
    "target", "out", "bin", "obj",
    ".gradle", ".mvn", "coverage", ".coverage",
    ".terraform", ".serverless",
    "vendor", "Pods", ".bundle",
    "cache", ".cache", ".npm", ".yarn", ".pnpm",
    ".turbo", ".parcel-cache",
}

# Default file extensions to exclude (binary, media, etc.)
DEFAULT_EXCLUDE_EXTENSIONS: Set[str] = {
    # Images
    ".png", ".jpg", ".jpeg", ".gif", ".bmp", ".ico", ".svg", ".webp", ".tiff",
    # Videos
    ".mp4", ".avi", ".mov", ".wmv", ".flv", ".mkv", ".webm",
    # Audio
    ".mp3", ".wav", ".ogg", ".flac", ".aac", ".wma",
    # Archives
    ".zip", ".tar", ".gz", ".bz2", ".7z", ".rar", ".xz",
    # Compiled/binary
    ".pyc", ".pyo", ".class", ".o", ".obj", ".so", ".dll", ".dylib",
    ".exe", ".msi", ".app", ".dmg", ".deb", ".rpm",
    ".wasm", ".bin",
    # Database
    ".db", ".sqlite", ".sqlite3",
    # Lock files (usually very large)
    ".lock",
    # Fonts
    ".ttf", ".otf", ".woff", ".woff2", ".eot",
    # Documents
    ".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx",
    # Logs
    ".log",
}

# Default file patterns to exclude
DEFAULT_EXCLUDE_PATTERNS: Set[str] = {
    "package-lock.json", "yarn.lock", "pnpm-lock.yaml",
    "Cargo.lock", "poetry.lock", "composer.lock",
    ".DS_Store", "Thumbs.db", "desktop.ini",
    ".gitkeep", ".gitignore",
}

# Max file size in bytes (default 5MB)
DEFAULT_MAX_FILE_SIZE: int = 5 * 1024 * 1024


@dataclass
class FilterConfig:
    """Configuration for file filtering."""
    exclude_dirs: Set[str] = field(default_factory=lambda: set(DEFAULT_EXCLUDE_DIRS))
    exclude_extensions: Set[str] = field(default_factory=lambda: set(DEFAULT_EXCLUDE_EXTENSIONS))
    exclude_patterns: Set[str] = field(default_factory=lambda: set(DEFAULT_EXCLUDE_PATTERNS))
    include_extensions: Optional[Set[str]] = None  # If set, only include these
    max_file_size: int = DEFAULT_MAX_FILE_SIZE
    include_hidden: bool = False
    custom_exclude_dirs: Set[str] = field(default_factory=set)
    custom_include_extensions: Set[str] = field(default_factory=set)
    custom_exclude_extensions: Set[str] = field(default_factory=set)


class FileFilter:
    """Filters files based on configurable rules."""

    def __init__(self, config: Optional[FilterConfig] = None):
        self.config = config or FilterConfig()

    def should_include_dir(self, dirname: str, is_hidden: bool = False) -> bool:
        """Check if a directory should be included in scanning."""
        if is_hidden and not self.config.include_hidden:
            return False
        if dirname in self.config.exclude_dirs:
            return False
        if dirname in self.config.custom_exclude_dirs:
            return False
        return True

    def should_include_file(self, filepath: str) -> bool:
        """Check if a file should be included in the output."""
        basename = os.path.basename(filepath)

        # Check exclude patterns
        if basename in self.config.exclude_patterns:
            return False

        # Check hidden files
        if basename.startswith(".") and not self.config.include_hidden:
            return False

        # Get extension
        _, ext = os.path.splitext(filepath)
        ext = ext.lower()

        # Check exclude extensions
        if ext in self.config.exclude_extensions:
            return False
        if ext in self.config.custom_exclude_extensions:
            return False

        # If include_extensions is set, only include those
        if self.config.include_extensions is not None:
            if ext not in self.config.include_extensions and ext not in self.config.custom_include_extensions:
                return False

        # Check file size
        try:
            file_size = os.path.getsize(filepath)
            if file_size > self.config.max_file_size:
                return False
            if file_size == 0:
                return False
        except OSError:
            return False

        return True

    def collect_files(self, project_path: str) -> List[str]:
        """Collect all files that pass the filter."""
        result = []
        for root, dirs, files in os.walk(project_path):
            # Filter directories in-place to prevent walking into excluded dirs
            dirs[:] = [
                d for d in dirs
                if self.should_include_dir(d, is_hidden=d.startswith("."))
            ]

            for filename in files:
                filepath = os.path.join(root, filename)
                if self.should_include_file(filepath):
                    result.append(filepath)

        return sorted(result)

    def get_tree_files(self, project_path: str) -> List[str]:
        """Collect all files for tree generation (less restrictive)."""
        result = []
        for root, dirs, files in os.walk(project_path):
            dirs[:] = [
                d for d in dirs
                if d not in self.config.exclude_dirs
                and d not in self.config.custom_exclude_dirs
                and not (d.startswith(".") and not self.config.include_hidden)
            ]

            for filename in files:
                filepath = os.path.join(root, filename)
                result.append(filepath)

        return sorted(result)
