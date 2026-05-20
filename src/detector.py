"""
Technology detection module for CodePack.
Identifies project technologies based on file extensions, config files, and directory structure.
"""

import os
from typing import Dict, List, Set, Tuple
from dataclasses import dataclass, field


@dataclass
class TechProfile:
    """Represents a detected technology profile."""
    languages: List[str] = field(default_factory=list)
    frameworks: List[str] = field(default_factory=list)
    tools: List[str] = field(default_factory=list)
    package_managers: List[str] = field(default_factory=list)
    confidence: Dict[str, float] = field(default_factory=dict)


# Language definitions: extension -> language name
LANGUAGE_MAP: Dict[str, str] = {
    ".py": "Python", ".pyw": "Python", ".pyi": "Python", ".pyx": "Python",
    ".js": "JavaScript", ".jsx": "JavaScript (JSX)", ".mjs": "JavaScript",
    ".ts": "TypeScript", ".tsx": "TypeScript (TSX)", ".mts": "TypeScript",
    ".java": "Java", ".kt": "Kotlin", ".kts": "Kotlin",
    ".go": "Go", ".rs": "Rust", ".c": "C", ".h": "C/C++ Header",
    ".cpp": "C++", ".cc": "C++", ".cxx": "C++", ".hpp": "C++ Header",
    ".cs": "C#", ".vb": "Visual Basic",
    ".rb": "Ruby", ".rake": "Ruby",
    ".php": "PHP", ".phtml": "PHP",
    ".swift": "Swift", ".m": "Objective-C", ".mm": "Objective-C++",
    ".scala": "Scala", ".sbt": "Scala",
    ".r": "R", ".R": "R",
    ".lua": "Lua", ".pl": "Perl", ".pm": "Perl",
    ".ex": "Elixir", ".exs": "Elixir",
    ".erl": "Erlang", ".hrl": "Erlang",
    ".hs": "Haskell", ".lhs": "Haskell",
    ".clj": "Clojure", ".cljs": "ClojureScript",
    ".dart": "Dart", ".vue": "Vue", ".svelte": "Svelte",
    ".zig": "Zig", ".nim": "Nim", ".v": "V",
    ".toml": "TOML", ".yaml": "YAML", ".yml": "YAML",
    ".json": "JSON", ".xml": "XML", ".html": "HTML", ".htm": "HTML",
    ".css": "CSS", ".scss": "SCSS", ".sass": "SASS", ".less": "LESS",
    ".sql": "SQL", ".graphql": "GraphQL", ".gql": "GraphQL",
    ".sh": "Shell", ".bash": "Shell", ".zsh": "Shell", ".fish": "Shell",
    ".ps1": "PowerShell", ".bat": "Batch", ".cmd": "Batch",
    ".dockerfile": "Dockerfile",
    ".tf": "HCL", ".proto": "Protocol Buffers",
    ".wasm": "WebAssembly", ".asm": "Assembly",
    ".md": "Markdown", ".rst": "reStructuredText", ".txt": "Plain Text",
    ".ini": "INI", ".cfg": "Config", ".conf": "Config",
    ".gradle": "Gradle", ".cmake": "CMake",
}

# Framework/config file indicators
FRAMEWORK_INDICATORS: Dict[str, List[str]] = {
    "React": ["package.json", "jsx", "tsx"],
    "Vue": ["vue.config.js", "vite.config.ts", ".vue"],
    "Angular": ["angular.json", "angular-cli.json"],
    "Svelte": ["svelte.config.js", ".svelte"],
    "Next.js": ["next.config.js", "next.config.mjs", "next.config.ts"],
    "Nuxt": ["nuxt.config.js", "nuxt.config.ts"],
    "Django": ["manage.py", "settings.py"],
    "Flask": [],  # Detected via imports
    "FastAPI": [],  # Detected via imports
    "Express": [],  # Detected via package.json
    "Spring Boot": ["pom.xml", "build.gradle"],
    "Rails": ["Gemfile", "config/routes.rb"],
    "Laravel": ["artisan", "composer.json"],
    "Flutter": ["pubspec.yaml", "lib/main.dart"],
    "Android": ["AndroidManifest.xml", "build.gradle"],
    "iOS": ["Podfile", ".xcodeproj"],
    "Docker": ["Dockerfile", "docker-compose.yml", "docker-compose.yaml"],
    "Kubernetes": ["k8s/", "kubernetes/", "deployment.yaml"],
    "Terraform": [".tf", "terraform.tfvars"],
    "Ansible": ["ansible.cfg", "playbook.yml"],
}

# Package manager indicators
PACKAGE_MANAGER_INDICATORS: Dict[str, List[str]] = {
    "pip": ["requirements.txt", "setup.py", "setup.cfg", "pyproject.toml"],
    "npm": ["package.json", "package-lock.json"],
    "yarn": ["yarn.lock", ".yarnrc.yml"],
    "pnpm": ["pnpm-lock.yaml", ".pnpmfile.cjs"],
    "cargo": ["Cargo.toml", "Cargo.lock"],
    "go modules": ["go.mod", "go.sum"],
    "maven": ["pom.xml"],
    "gradle": ["build.gradle", "build.gradle.kts"],
    "composer": ["composer.json", "composer.lock"],
    "gem": ["Gemfile", "Gemfile.lock"],
    "pub": ["pubspec.yaml", "pubspec.lock"],
}

# Tool indicators
TOOL_INDICATORS: Dict[str, List[str]] = {
    "Git": [".git"],
    "ESLint": [".eslintrc.js", ".eslintrc.json", ".eslintrc.yml", "eslint.config.js"],
    "Prettier": [".prettierrc", ".prettierrc.js", ".prettierrc.json"],
    "TypeScript": ["tsconfig.json"],
    "Jest": ["jest.config.js", "jest.config.ts"],
    "pytest": ["pytest.ini", "setup.cfg", "pyproject.toml"],
    "Black": ["pyproject.toml"],
    "mypy": ["mypy.ini", ".mypy.ini"],
    "GitHub Actions": [".github/workflows/"],
    "GitLab CI": [".gitlab-ci.yml"],
    "Travis CI": [".travis.yml"],
    "CircleCI": [".circleci/"],
    "VS Code": [".vscode/"],
    "JetBrains": [".idea/"],
}


class TechDetector:
    """Detects technologies used in a project directory."""

    def __init__(self, project_path: str):
        self.project_path = project_path
        self._files: List[str] = []
        self._dirs: List[str] = []
        self._file_contents_cache: Dict[str, str] = {}

    def scan(self) -> None:
        """Scan the project directory to collect files and directories."""
        self._files = []
        self._dirs = []
        for root, dirs, files in os.walk(self.project_path):
            self._dirs.extend(dirs)
            for f in files:
                self._files.append(os.path.join(root, f))

    def detect(self) -> TechProfile:
        """Detect all technologies in the project."""
        if not self._files:
            self.scan()

        profile = TechProfile()

        # Detect languages from extensions
        detected_languages: Dict[str, int] = {}
        for filepath in self._files:
            _, ext = os.path.splitext(filepath)
            ext = ext.lower()
            if ext in LANGUAGE_MAP:
                lang = LANGUAGE_MAP[ext]
                detected_languages[lang] = detected_languages.get(lang, 0) + 1

        # Sort by frequency
        sorted_langs = sorted(detected_languages.items(), key=lambda x: x[1], reverse=True)
        profile.languages = [lang for lang, _ in sorted_langs]
        for lang, count in sorted_langs:
            profile.confidence[lang] = min(count / max(len(self._files), 1) * 10, 1.0)

        # Detect frameworks
        profile.frameworks = self._detect_frameworks()

        # Detect package managers
        profile.package_managers = self._detect_package_managers()

        # Detect tools
        profile.tools = self._detect_tools()

        return profile

    def _detect_frameworks(self) -> List[str]:
        """Detect frameworks from config files and file patterns."""
        detected = []
        filenames = [os.path.basename(f) for f in self._files]
        extensions = set()
        for f in self._files:
            _, ext = os.path.splitext(f)
            extensions.add(ext.lower())

        # Detect languages to check for Python frameworks
        detected_langs = set()
        for f in self._files:
            _, ext = os.path.splitext(f)
            ext = ext.lower()
            if ext in LANGUAGE_MAP:
                detected_langs.add(LANGUAGE_MAP[ext])

        for framework, indicators in FRAMEWORK_INDICATORS.items():
            for indicator in indicators:
                if indicator.startswith("."):
                    # Directory indicator
                    if any(indicator in d for d in self._dirs):
                        detected.append(framework)
                        break
                elif indicator in filenames:
                    detected.append(framework)
                    break
                elif indicator in extensions:
                    detected.append(framework)
                    break

        # Python framework detection via imports
        if "Python" in detected_langs:
            for filepath in self._files:
                if filepath.endswith(".py"):
                    content = self._read_file_cached(filepath)
                    if content:
                        if "import flask" in content or "from flask" in content:
                            if "Flask" not in detected:
                                detected.append("Flask")
                        if "import fastapi" in content or "from fastapi" in content:
                            if "FastAPI" not in detected:
                                detected.append("FastAPI")
                        if "import django" in content or "from django" in content:
                            if "Django" not in detected:
                                detected.append("Django")

        return detected

    def _detect_package_managers(self) -> List[str]:
        """Detect package managers from config files."""
        detected = []
        filenames = [os.path.basename(f) for f in self._files]

        for pm, indicators in PACKAGE_MANAGER_INDICATORS.items():
            for indicator in indicators:
                if indicator in filenames:
                    detected.append(pm)
                    break

        return detected

    def _detect_tools(self) -> List[str]:
        """Detect development tools from config files."""
        detected = []
        filenames = [os.path.join(os.path.relpath(os.path.dirname(f), self.project_path),
                                  os.path.basename(f)) for f in self._files]
        basenames = [os.path.basename(f) for f in self._files]

        for tool, indicators in TOOL_INDICATORS.items():
            for indicator in indicators:
                if indicator.endswith("/"):
                    # Directory indicator
                    if any(d == indicator.rstrip("/") for d in self._dirs):
                        detected.append(tool)
                        break
                elif indicator in basenames:
                    detected.append(tool)
                    break

        return detected

    def _read_file_cached(self, filepath: str) -> str:
        """Read file content with caching."""
        if filepath in self._file_contents_cache:
            return self._file_contents_cache[filepath]
        try:
            with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
                content = f.read(8192)  # Only read first 8KB for detection
                self._file_contents_cache[filepath] = content
                return content
        except (IOError, OSError):
            return ""

    def get_relevant_extensions(self) -> Set[str]:
        """Get file extensions relevant to the detected languages."""
        if not self._files:
            self.scan()

        ext_count: Dict[str, int] = {}
        for filepath in self._files:
            _, ext = os.path.splitext(filepath)
            ext = ext.lower()
            if ext and ext in LANGUAGE_MAP:
                ext_count[ext] = ext_count.get(ext, 0) + 1

        return set(ext_count.keys())


def profile_languages(profile: 'TechProfile') -> List[str]:
    """Helper to get languages from a profile (for internal use)."""
    return profile.languages
