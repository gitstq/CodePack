"""
Statistics module for CodePack.
Analyzes project code statistics and complexity metrics.
"""

import os
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, field
from collections import defaultdict


@dataclass
class FileStats:
    """Statistics for a single file."""
    path: str
    lines: int = 0
    code_lines: int = 0
    blank_lines: int = 0
    comment_lines: int = 0
    size_bytes: int = 0
    language: str = "Unknown"


@dataclass
class ProjectStats:
    """Statistics for the entire project."""
    total_files: int = 0
    total_lines: int = 0
    total_code_lines: int = 0
    total_blank_lines: int = 0
    total_comment_lines: int = 0
    total_size_bytes: int = 0
    language_distribution: Dict[str, int] = field(default_factory=dict)
    extension_distribution: Dict[str, int] = field(default_factory=dict)
    largest_files: List[FileStats] = field(default_factory=list)
    file_stats: List[FileStats] = field(default_factory=list)

    @property
    def total_size_human(self) -> str:
        return self._format_size(self.total_size_bytes)

    @staticmethod
    def _format_size(size: int) -> str:
        for unit in ["B", "KB", "MB", "GB"]:
            if size < 1024:
                return f"{size:.1f} {unit}"
            size /= 1024
        return f"{size:.1f} TB"

    def get_complexity_score(self) -> str:
        """Calculate a simple project complexity score."""
        if self.total_code_lines == 0:
            return "Trivial"
        ratio = self.total_comment_lines / max(self.total_code_lines, 1)
        if self.total_code_lines < 100:
            return "Very Small"
        elif self.total_code_lines < 500:
            return "Small"
        elif self.total_code_lines < 2000:
            return "Medium"
        elif self.total_code_lines < 10000:
            return "Large"
        elif self.total_code_lines < 50000:
            return "Very Large"
        else:
            return "Massive"


# Comment patterns for different languages
COMMENT_PATTERNS: Dict[str, Tuple[List[str], List[str]]] = {
    ".py": (["#"], ['"""', "'''"]),
    ".js": (["//"], ["/*", "*/"]),
    ".jsx": (["//"], ["/*", "*/"]),
    ".ts": (["//"], ["/*", "*/"]),
    ".tsx": (["//"], ["/*", "*/"]),
    ".java": (["//"], ["/*", "*/"]),
    ".kt": (["//"], ["/*", "*/"]),
    ".go": (["//"], ["/*", "*/"]),
    ".rs": (["//"], ["/*", "*/"]),
    ".c": (["//"], ["/*", "*/"]),
    ".cpp": (["//"], ["/*", "*/"]),
    ".h": (["//"], ["/*", "*/"]),
    ".hpp": (["//"], ["/*", "*/"]),
    ".cs": (["//"], ["/*", "*/"]),
    ".rb": (["#"], ["=begin", "=end"]),
    ".php": (["//", "#"], ["/*", "*/"]),
    ".swift": (["//"], ["/*", "*/"]),
    ".scala": (["//"], ["/*", "*/"]),
    ".r": (["#"], []),
    ".lua": (["--"], [["--[[", "]]"]]),
    ".sh": (["#"], []),
    ".bash": (["#"], []),
    ".sql": (["--"], ["/*", "*/"]),
    ".html": ([], ["<!--", "-->"]),
    ".css": ([], ["/*", "*/"]),
    ".scss": (["//"], ["/*", "*/"]),
    ".dart": (["//"], ["/*", "*/"]),
    ".vue": (["//"], ["<!--", "-->"]),
    ".toml": (["#"], []),
    ".yaml": (["#"], []),
    ".yml": (["#"], []),
    ".ini": (["#", ";"], []),
    ".cfg": (["#"], []),
    ".graphql": (["#"], ["\"\"\""]),
    ".proto": (["//"], ["/*", "*/"]),
}

# Default: use # for single-line comments
DEFAULT_LINE_COMMENT = ["#"]
DEFAULT_BLOCK_COMMENT = []


class StatsAnalyzer:
    """Analyzes project statistics."""

    def __init__(self, project_path: str):
        self.project_path = project_path

    def analyze(self, files: List[str]) -> ProjectStats:
        """Analyze statistics for all given files."""
        stats = ProjectStats()
        all_file_stats = []

        for filepath in files:
            file_stat = self._analyze_file(filepath)
            if file_stat:
                all_file_stats.append(file_stat)

        stats.file_stats = all_file_stats
        stats.total_files = len(all_file_stats)

        for fs in all_file_stats:
            stats.total_lines += fs.lines
            stats.total_code_lines += fs.code_lines
            stats.total_blank_lines += fs.blank_lines
            stats.total_comment_lines += fs.comment_lines
            stats.total_size_bytes += fs.size_bytes

            # Language distribution
            stats.language_distribution[fs.language] = (
                stats.language_distribution.get(fs.language, 0) + fs.code_lines
            )

            # Extension distribution
            _, ext = os.path.splitext(fs.path)
            ext = ext.lower()
            stats.extension_distribution[ext] = (
                stats.extension_distribution.get(ext, 0) + 1
            )

        # Sort distributions
        stats.language_distribution = dict(
            sorted(stats.language_distribution.items(), key=lambda x: x[1], reverse=True)
        )
        stats.extension_distribution = dict(
            sorted(stats.extension_distribution.items(), key=lambda x: x[1], reverse=True)
        )

        # Top 10 largest files
        stats.largest_files = sorted(all_file_stats, key=lambda x: x.size_bytes, reverse=True)[:10]

        return stats

    def _analyze_file(self, filepath: str) -> Optional[FileStats]:
        """Analyze a single file."""
        try:
            size = os.path.getsize(filepath)
        except OSError:
            return None

        _, ext = os.path.splitext(filepath)
        ext = ext.lower()

        # Determine language
        from src.detector import LANGUAGE_MAP
        language = LANGUAGE_MAP.get(ext, "Other")

        try:
            with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read()
        except (IOError, OSError):
            return FileStats(path=filepath, size_bytes=size, language=language)

        lines = content.splitlines()
        total_lines = len(lines)

        # Get comment patterns for this file type
        patterns = COMMENT_PATTERNS.get(ext, (DEFAULT_LINE_COMMENT, DEFAULT_BLOCK_COMMENT))
        line_comments = patterns[0]
        block_comment_start = patterns[1][0] if patterns[1] else ""
        block_comment_end = patterns[1][1] if len(patterns[1]) > 1 else ""

        code_lines = 0
        blank_lines = 0
        comment_lines = 0
        in_block_comment = False

        for line in lines:
            stripped = line.strip()

            if not stripped:
                blank_lines += 1
                continue

            if in_block_comment:
                comment_lines += 1
                if block_comment_end and block_comment_end in stripped:
                    in_block_comment = False
                continue

            # Check for block comment start
            if block_comment_start and stripped.startswith(block_comment_start):
                comment_lines += 1
                if block_comment_end and block_comment_end in stripped[len(block_comment_start):]:
                    pass  # Single-line block comment
                else:
                    in_block_comment = True
                continue

            # Check for line comments
            is_comment = False
            for lc in line_comments:
                if stripped.startswith(lc):
                    comment_lines += 1
                    is_comment = True
                    break

            if not is_comment:
                code_lines += 1

        return FileStats(
            path=filepath,
            lines=total_lines,
            code_lines=code_lines,
            blank_lines=blank_lines,
            comment_lines=comment_lines,
            size_bytes=size,
            language=language,
        )
