"""
Unit tests for CodePack modules.
"""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.filters import FileFilter, FilterConfig
from src.detector import TechDetector, LANGUAGE_MAP
from src.tree import TreeGenerator
from src.stats import StatsAnalyzer


class TestFileFilter(unittest.TestCase):
    """Test FileFilter functionality."""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        # Create test files
        os.makedirs(os.path.join(self.temp_dir, "src"))
        os.makedirs(os.path.join(self.temp_dir, "node_modules", "pkg"))
        os.makedirs(os.path.join(self.temp_dir, ".git"))
        os.makedirs(os.path.join(self.temp_dir, "__pycache__"))

        # Create source files
        with open(os.path.join(self.temp_dir, "src", "main.py"), "w") as f:
            f.write("print('hello')\n")
        with open(os.path.join(self.temp_dir, "src", "utils.js"), "w") as f:
            f.write("console.log('hello');\n")
        with open(os.path.join(self.temp_dir, "README.md"), "w") as f:
            f.write("# Test\n")
        with open(os.path.join(self.temp_dir, "node_modules", "pkg", "index.js"), "w") as f:
            f.write("module.exports = {};\n")
        with open(os.path.join(self.temp_dir, ".git", "config"), "w") as f:
            f.write("[core]\n")
        with open(os.path.join(self.temp_dir, "__pycache__", "main.pyc"), "wb") as f:
            f.write(b"\x00" * 10)

    def test_default_filter(self):
        """Test default filtering excludes common dirs."""
        config = FilterConfig()
        filt = FileFilter(config)
        files = filt.collect_files(self.temp_dir)
        basenames = [os.path.basename(f) for f in files]
        self.assertIn("main.py", basenames)
        self.assertIn("utils.js", basenames)
        self.assertIn("README.md", basenames)
        # Should exclude node_modules, .git, __pycache__
        for f in files:
            self.assertNotIn("node_modules", f)
            self.assertNotIn(".git", f)
            self.assertNotIn("__pycache__", f)

    def test_include_extensions(self):
        """Test include_extensions filter."""
        config = FilterConfig(include_extensions={".py"})
        filt = FileFilter(config)
        files = filt.collect_files(self.temp_dir)
        for f in files:
            self.assertTrue(f.endswith(".py"))

    def test_exclude_dir(self):
        """Test custom exclude directory."""
        config = FilterConfig(custom_exclude_dirs={"src"})
        filt = FileFilter(config)
        files = filt.collect_files(self.temp_dir)
        for f in files:
            self.assertNotIn("src", f)

    def test_should_include_file(self):
        """Test individual file inclusion."""
        config = FilterConfig()
        filt = FileFilter(config)
        # Create the test files first
        test_file = os.path.join(self.temp_dir, "test.py")
        with open(test_file, "w") as f:
            f.write("print('hello')\n")
        self.assertTrue(filt.should_include_file(test_file))
        test_pyc = os.path.join(self.temp_dir, "test.pyc")
        with open(test_pyc, "wb") as f:
            f.write(b"\x00" * 10)
        self.assertFalse(filt.should_include_file(test_pyc))
        test_exe = os.path.join(self.temp_dir, "test.exe")
        with open(test_exe, "wb") as f:
            f.write(b"\x00" * 10)
        self.assertFalse(filt.should_include_file(test_exe))

    def tearDown(self):
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)


class TestTechDetector(unittest.TestCase):
    """Test TechDetector functionality."""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.temp_dir, "src"))
        with open(os.path.join(self.temp_dir, "src", "app.py"), "w") as f:
            f.write("from flask import Flask\napp = Flask(__name__)\n")
        with open(os.path.join(self.temp_dir, "src", "index.ts"), "w") as f:
            f.write("console.log('hello');\n")
        with open(os.path.join(self.temp_dir, "package.json"), "w") as f:
            f.write('{"name": "test", "dependencies": {}}\n')
        with open(os.path.join(self.temp_dir, "tsconfig.json"), "w") as f:
            f.write('{"compilerOptions": {}}\n')

    def test_detect_languages(self):
        """Test language detection."""
        detector = TechDetector(self.temp_dir)
        detector.scan()
        profile = detector.detect()
        self.assertIn("Python", profile.languages)
        self.assertIn("TypeScript", profile.languages)

    def test_detect_tools(self):
        """Test tool detection."""
        detector = TechDetector(self.temp_dir)
        detector.scan()
        profile = detector.detect()
        self.assertIn("TypeScript", profile.tools)

    def test_detect_package_managers(self):
        """Test package manager detection."""
        detector = TechDetector(self.temp_dir)
        detector.scan()
        profile = detector.detect()
        self.assertIn("npm", profile.package_managers)

    def tearDown(self):
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)


class TestTreeGenerator(unittest.TestCase):
    """Test TreeGenerator functionality."""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        os.makedirs(os.path.join(self.temp_dir, "src"))
        with open(os.path.join(self.temp_dir, "src", "main.py"), "w") as f:
            f.write("print('hello')\n")
        with open(os.path.join(self.temp_dir, "README.md"), "w") as f:
            f.write("# Test\n")

    def test_generate_tree(self):
        """Test tree generation."""
        tree_gen = TreeGenerator(self.temp_dir, max_depth=5)
        tree = tree_gen.generate()
        self.assertIn("src", tree)
        self.assertIn("main.py", tree)
        self.assertIn("README.md", tree)

    def test_generate_simple_tree(self):
        """Test simple tree generation."""
        tree_gen = TreeGenerator(self.temp_dir)
        files = [
            os.path.join(self.temp_dir, "src", "main.py"),
            os.path.join(self.temp_dir, "README.md"),
        ]
        tree = tree_gen.generate_simple(files)
        self.assertIn("src", tree)
        self.assertIn("main.py", tree)

    def tearDown(self):
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)


class TestStatsAnalyzer(unittest.TestCase):
    """Test StatsAnalyzer functionality."""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        with open(os.path.join(self.temp_dir, "test.py"), "w") as f:
            f.write("# Comment line\n\ndef hello():\n    print('hello')\n    return True\n\n")
        with open(os.path.join(self.temp_dir, "test.js"), "w") as f:
            f.write("// JS comment\nfunction test() {\n  return 1;\n}\n")

    def test_analyze_stats(self):
        """Test statistics analysis."""
        analyzer = StatsAnalyzer(self.temp_dir)
        files = [
            os.path.join(self.temp_dir, "test.py"),
            os.path.join(self.temp_dir, "test.js"),
        ]
        stats = analyzer.analyze(files)
        self.assertEqual(stats.total_files, 2)
        self.assertGreater(stats.total_lines, 0)
        self.assertGreater(stats.total_code_lines, 0)
        self.assertGreater(stats.total_comment_lines, 0)
        self.assertIn("Python", stats.language_distribution)

    def test_complexity_score(self):
        """Test complexity scoring."""
        analyzer = StatsAnalyzer(self.temp_dir)
        stats = analyzer.analyze([
            os.path.join(self.temp_dir, "test.py"),
        ])
        score = stats.get_complexity_score()
        self.assertIsInstance(score, str)
        self.assertTrue(len(score) > 0)

    def tearDown(self):
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)


class TestLanguageMap(unittest.TestCase):
    """Test LANGUAGE_MAP completeness."""

    def test_common_languages(self):
        """Ensure common languages are mapped."""
        expected = [".py", ".js", ".ts", ".java", ".go", ".rs", ".cpp", ".rb", ".php"]
        for ext in expected:
            self.assertIn(ext, LANGUAGE_MAP, f"Missing mapping for {ext}")


if __name__ == "__main__":
    unittest.main()
