"""
CodePack - Lightweight Project Source Code Intelligent Packaging Engine
轻量级项目源码智能打包引擎

Usage:
    python -m codepack [PROJECT_PATH] [OPTIONS]

Examples:
    python -m codepack ./my-project
    python -m codepack ./my-project -f html
    python -m codepack ./my-project --stdout
"""

from src.main import main

if __name__ == "__main__":
    main()
