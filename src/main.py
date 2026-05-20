"""
CodePack - Lightweight Project Source Code Intelligent Packaging Engine
轻量级项目源码智能打包引擎

Main entry point with CLI interface.
Zero external dependencies - powered by Python standard library only.
"""

import os
import sys
import argparse
import textwrap
from typing import Optional, List

# Add src to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.detector import TechDetector, LANGUAGE_MAP
from src.filters import FileFilter, FilterConfig
from src.tree import TreeGenerator
from src.stats import StatsAnalyzer
from src.generator import get_generator


# ANSI color codes
class Colors:
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    RED = "\033[91m"
    GREEN = "\033[92m"
    YELLOW = "\033[93m"
    BLUE = "\033[94m"
    MAGENTA = "\033[95m"
    CYAN = "\033[96m"
    WHITE = "\033[97m"

    @staticmethod
    def disable():
        Colors.RESET = ""
        Colors.BOLD = ""
        Colors.DIM = ""
        Colors.RED = ""
        Colors.GREEN = ""
        Colors.YELLOW = ""
        Colors.BLUE = ""
        Colors.MAGENTA = ""
        Colors.CYAN = ""
        Colors.WHITE = ""


def print_banner():
    """Print the CodePack banner."""
    banner = f"""
{Colors.CYAN}{Colors.BOLD}  ╔══════════════════════════════════════════════╗
  ║                                              ║
  ║   📦 CodePack v1.0.0                        ║
  ║   Lightweight Project Source Code            ║
  ║   Intelligent Packaging Engine              ║
  ║                                              ║
  ╚══════════════════════════════════════════════╝{Colors.RESET}
"""
    print(banner)


def print_step(step: int, total: int, message: str):
    """Print a step indicator."""
    print(f"\n{Colors.BLUE}{Colors.BOLD}  [{step}/{total}]{Colors.RESET} {message}")


def print_success(message: str):
    """Print a success message."""
    print(f"  {Colors.GREEN}✅ {message}{Colors.RESET}")


def print_info(message: str):
    """Print an info message."""
    print(f"  {Colors.CYAN}ℹ️  {message}{Colors.RESET}")


def print_warning(message: str):
    """Print a warning message."""
    print(f"  {Colors.YELLOW}⚠️  {message}{Colors.RESET}")


def print_error(message: str):
    """Print an error message."""
    print(f"  {Colors.RED}❌ {message}{Colors.RESET}")


def run_codepack(
    project_path: str,
    output_format: str = "markdown",
    output_path: Optional[str] = None,
    max_file_size: int = 5 * 1024 * 1024,
    include_hidden: bool = False,
    max_depth: int = 10,
    show_tree_sizes: bool = False,
    no_color: bool = False,
    stdout: bool = False,
    include_extensions: Optional[List[str]] = None,
    exclude_dirs: Optional[List[str]] = None,
) -> bool:
    """
    Main CodePack execution function.

    Args:
        project_path: Path to the project directory
        output_format: Output format (markdown, html, text)
        output_path: Output file path (auto-generated if None)
        max_file_size: Maximum file size in bytes
        include_hidden: Whether to include hidden files
        max_depth: Maximum directory depth for tree
        show_tree_sizes: Whether to show file sizes in tree
        no_color: Disable colored output
        stdout: Output to stdout instead of file
        include_extensions: Only include these extensions
        exclude_dirs: Additional directories to exclude

    Returns:
        True if successful, False otherwise
    """
    if no_color:
        Colors.disable()

    TOTAL_STEPS = 6

    # Validate project path
    print_step(1, TOTAL_STEPS, "Validating project path...")
    project_path = os.path.abspath(project_path)
    if not os.path.isdir(project_path):
        print_error(f"Directory not found: {project_path}")
        return False
    project_name = os.path.basename(project_path)
    print_success(f"Project found: {project_name}")

    # Configure filters
    print_step(2, TOTAL_STEPS, "Configuring file filters...")
    config = FilterConfig(
        max_file_size=max_file_size,
        include_hidden=include_hidden,
    )
    if include_extensions:
        config.include_extensions = {ext if ext.startswith(".") else f".{ext}" for ext in include_extensions}
    if exclude_dirs:
        config.custom_exclude_dirs = set(exclude_dirs)

    file_filter = FileFilter(config)
    print_success("Filter configuration ready")

    # Collect files
    print_step(3, TOTAL_STEPS, "Scanning project files...")
    files = file_filter.collect_files(project_path)
    if not files:
        print_warning("No files found matching the filter criteria")
        return False
    print_success(f"Found {len(files)} files to process")

    # Detect technologies
    print_step(4, TOTAL_STEPS, "Detecting technologies...")
    detector = TechDetector(project_path)
    detector.scan()
    tech_profile = detector.detect()
    print_success(f"Detected {len(tech_profile.languages)} languages, "
                  f"{len(tech_profile.frameworks)} frameworks, "
                  f"{len(tech_profile.tools)} tools")

    # Analyze statistics
    print_info("Analyzing code statistics...")
    analyzer = StatsAnalyzer(project_path)
    project_stats = analyzer.analyze(files)
    print_success(f"Analyzed {project_stats.total_lines:,} total lines")

    # Generate tree
    print_info("Generating directory tree...")
    tree_gen = TreeGenerator(
        project_path,
        exclude_dirs=config.exclude_dirs | config.custom_exclude_dirs,
        max_depth=max_depth,
        show_file_sizes=show_tree_sizes,
    )
    tree = tree_gen.generate(files)

    # Read file contents
    print_info("Reading file contents...")
    files_content = []
    for filepath in files:
        rel_path = os.path.relpath(filepath, project_path)
        try:
            with open(filepath, "r", encoding="utf-8", errors="replace") as f:
                content = f.read()
            files_content.append((rel_path, content))
        except (IOError, OSError) as e:
            print_warning(f"Could not read: {rel_path} ({e})")
    print_success(f"Read {len(files_content)} files")

    # Generate output
    print_step(5, TOTAL_STEPS, f"Generating {output_format} output...")
    generator = get_generator(
        format_type=output_format,
        project_path=project_path,
        tree=tree,
        files_content=files_content,
        tech_profile=tech_profile,
        project_stats=project_stats,
    )
    output = generator.generate()

    # Write output
    print_step(6, TOTAL_STEPS, "Writing output...")
    if stdout:
        print(output)
    else:
        if output_path is None:
            ext_map = {"markdown": ".md", "html": ".html", "text": ".txt"}
            ext = ext_map.get(output_format, ".txt")
            output_path = os.path.join(project_path, f"codepack_report{ext}")

        output_path = os.path.abspath(output_path)
        os.makedirs(os.path.dirname(output_path) if os.path.dirname(output_path) else ".", exist_ok=True)

        with open(output_path, "w", encoding="utf-8") as f:
            f.write(output)

        output_size = os.path.getsize(output_path)
        print_success(f"Report saved: {output_path}")

    # Print summary
    print(f"\n{Colors.BOLD}{'=' * 50}{Colors.RESET}")
    print(f"  {Colors.CYAN}📊 Summary{Colors.RESET}")
    print(f"{'=' * 50}")
    print(f"  {Colors.WHITE}Project:{Colors.RESET}       {project_name}")
    print(f"  {Colors.WHITE}Files:{Colors.RESET}          {project_stats.total_files}")
    print(f"  {Colors.WHITE}Code Lines:{Colors.RESET}     {project_stats.total_code_lines:,}")
    print(f"  {Colors.WHITE}Languages:{Colors.RESET}      {', '.join(tech_profile.languages[:5])}")
    print(f"  {Colors.WHITE}Complexity:{Colors.RESET}     {project_stats.get_complexity_score()}")
    if not stdout:
        print(f"  {Colors.WHITE}Output:{Colors.RESET}        {output_path}")
        print(f"  {Colors.WHITE}Output Size:{Colors.RESET}    {output_size:,} bytes")
    print(f"{'=' * 50}\n")

    return True


def main():
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        prog="codepack",
        description="📦 CodePack - Lightweight Project Source Code Intelligent Packaging Engine",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=textwrap.dedent("""
        Examples:
          codepack ./my-project                    # Generate Markdown report
          codepack ./my-project -f html            # Generate HTML report
          codepack ./my-project -f text -o out.txt # Generate text report to file
          codepack ./my-project --stdout           # Output to stdout
          codepack ./my-project --ext .py .ts      # Only include Python and TypeScript
          codepack ./my-project --exclude-dir tests # Exclude tests directory
        """),
    )

    parser.add_argument(
        "project",
        nargs="?",
        default=".",
        help="Path to the project directory (default: current directory)",
    )
    parser.add_argument(
        "-f", "--format",
        choices=["markdown", "html", "text"],
        default="markdown",
        help="Output format (default: markdown)",
    )
    parser.add_argument(
        "-o", "--output",
        default=None,
        help="Output file path (default: codepack_report.<ext> in project dir)",
    )
    parser.add_argument(
        "--max-size",
        type=int,
        default=5 * 1024 * 1024,
        help="Maximum file size in bytes to include (default: 5MB)",
    )
    parser.add_argument(
        "--include-hidden",
        action="store_true",
        help="Include hidden files and directories",
    )
    parser.add_argument(
        "--max-depth",
        type=int,
        default=10,
        help="Maximum directory depth for tree (default: 10)",
    )
    parser.add_argument(
        "--show-sizes",
        action="store_true",
        help="Show file sizes in directory tree",
    )
    parser.add_argument(
        "--no-color",
        action="store_true",
        help="Disable colored output",
    )
    parser.add_argument(
        "--stdout",
        action="store_true",
        help="Output to stdout instead of file",
    )
    parser.add_argument(
        "--ext",
        nargs="+",
        default=None,
        help="Only include files with these extensions (e.g., .py .ts .js)",
    )
    parser.add_argument(
        "--exclude-dir",
        nargs="+",
        default=None,
        help="Additional directories to exclude",
    )
    parser.add_argument(
        "-v", "--version",
        action="version",
        version="CodePack v1.0.0",
    )

    args = parser.parse_args()

    print_banner()

    success = run_codepack(
        project_path=args.project,
        output_format=args.format,
        output_path=args.output,
        max_file_size=args.max_size,
        include_hidden=args.include_hidden,
        max_depth=args.max_depth,
        show_tree_sizes=args.show_sizes,
        no_color=args.no_color,
        stdout=args.stdout,
        include_extensions=args.ext,
        exclude_dirs=args.exclude_dir,
    )

    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
