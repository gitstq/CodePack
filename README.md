# 📦 CodePack

**Lightweight Project Source Code Intelligent Packaging Engine**
**轻量级项目源码智能打包引擎**

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8+-blue.svg" alt="Python 3.8+">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="MIT License">
  <img src="https://img.shields.io/badge/Zero_Dependencies-✓-success.svg" alt="Zero Dependencies">
  <img src="https://img.shields.io/badge/Cross_Platform-✓-success.svg" alt="Cross Platform">
</p>

---

[English](#english) | [简体中文](#简体中文) | [繁體中文](#繁體中文)

---

## English

### 🎉 About

**CodePack** is a lightweight CLI tool that intelligently packages your entire project's source code into a single, beautifully formatted report file. It auto-detects technologies, analyzes code statistics, generates directory trees, and outputs in **Markdown**, **HTML** (with syntax highlighting), or **plain text** format.

**Why CodePack?**
- 🤖 Share your project context with AI coding assistants in one file
- 📋 Generate project documentation with code statistics
- 🔍 Quickly review project structure and code distribution
- 📤 Create portable code snapshots for review or archival

### ✨ Features

- 🔍 **Auto Technology Detection** — Identifies languages, frameworks, tools, and package managers
- 📊 **Code Statistics** — Lines of code, comments, blank lines, complexity scoring
- 📈 **Language Distribution** — Visual bar charts showing code distribution by language
- 🌳 **Directory Tree** — Clean, readable directory structure visualization
- 📝 **Multi-Format Output** — Markdown, HTML (with syntax highlighting), Plain Text
- 🎨 **Beautiful HTML Reports** — Dark theme with syntax highlighting, responsive design
- 🧹 **Smart Filtering** — Auto-excludes dependencies, binaries, caches, IDE configs
- ⚙️ **Highly Configurable** — Custom include/exclude rules, file size limits, depth control
- 🚀 **Zero Dependencies** — Powered by Python standard library only
- 💻 **Cross-Platform** — Works on Windows, macOS, Linux
- 📤 **Pipeline Friendly** — Supports stdout output for piping to other tools

### 🚀 Quick Start

**Requirements:** Python 3.8+

```bash
# Clone the repository
git clone https://github.com/gitstq/CodePack.git
cd CodePack

# Run CodePack on any project
python src/main.py /path/to/your/project

# Or install and use globally
pip install -e .
codepack /path/to/your/project
```

### 📖 Usage Guide

```bash
# Basic usage — generate Markdown report
python src/main.py ./my-project

# Generate HTML report with syntax highlighting
python src/main.py ./my-project -f html

# Generate plain text report
python src/main.py ./my-project -f text

# Output to stdout (pipe-friendly)
python src/main.py ./my-project --stdout

# Specify output file path
python src/main.py ./my-project -o ./reports/project.md

# Only include specific file types
python src/main.py ./my-project --ext .py .ts .js

# Exclude additional directories
python src/main.py ./my-project --exclude-dir tests docs

# Show file sizes in tree
python src/main.py ./my-project --show-sizes

# Include hidden files
python src/main.py ./my-project --include-hidden

# Set max file size (default: 5MB)
python src/main.py ./my-project --max-size 1048576
```

### 💡 Design Philosophy

CodePack was designed with these principles in mind:

1. **Zero Dependencies** — No external packages required, works with any Python 3.8+ installation
2. **Intelligent Defaults** — Sensible defaults that work for most projects out of the box
3. **Beautiful Output** — HTML reports feature a modern dark theme with syntax highlighting
4. **Configurable** — Power users can customize every aspect of the filtering and output
5. **Fast** — Efficient file scanning and processing, handles large projects gracefully

### 📦 Output Formats

| Format | Extension | Features |
|--------|-----------|----------|
| **Markdown** | `.md` | Syntax-fenced code blocks, tables, emoji headers |
| **HTML** | `.html` | Dark theme, syntax highlighting, responsive layout, bar charts |
| **Text** | `.txt` | Clean plain text, universal compatibility |

### 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feat/amazing-feature`)
3. Commit your changes (`git commit -m 'feat: add amazing feature'`)
4. Push to the branch (`git push origin feat/amazing-feature`)
5. Open a Pull Request

### 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

## 简体中文

### 🎉 项目介绍

**CodePack** 是一款轻量级命令行工具，能够将整个项目的源代码智能打包为单个、格式精美的报告文件。它自动检测技术栈、分析代码统计信息、生成目录树，并支持输出为 **Markdown**、**HTML**（含语法高亮）或**纯文本**格式。

**为什么选择 CodePack？**
- 🤖 将项目上下文打包为单文件，方便分享给 AI 编程助手
- 📋 生成包含代码统计的项目文档
- 🔍 快速审查项目结构和代码分布
- 📤 创建可移植的代码快照，用于审查或归档

### ✨ 核心特性

- 🔍 **自动技术检测** — 识别编程语言、框架、工具和包管理器
- 📊 **代码统计分析** — 代码行数、注释行、空行、复杂度评分
- 📈 **语言分布图** — 可视化柱状图展示各语言代码占比
- 🌳 **目录树生成** — 清晰可读的目录结构可视化
- 📝 **多格式输出** — Markdown、HTML（含语法高亮）、纯文本
- 🎨 **精美 HTML 报告** — 暗色主题、语法高亮、响应式设计
- 🧹 **智能过滤** — 自动排除依赖、二进制文件、缓存、IDE 配置
- ⚙️ **高度可配置** — 自定义包含/排除规则、文件大小限制、深度控制
- 🚀 **零外部依赖** — 仅使用 Python 标准库
- 💻 **跨平台兼容** — 支持 Windows、macOS、Linux
- 📤 **管道友好** — 支持 stdout 输出，方便管道操作

### 🚀 快速开始

**环境要求：** Python 3.8+

```bash
# 克隆仓库
git clone https://github.com/gitstq/CodePack.git
cd CodePack

# 对任意项目运行 CodePack
python src/main.py /path/to/your/project

# 或安装后全局使用
pip install -e .
codepack /path/to/your/project
```

### 📖 详细使用指南

```bash
# 基础用法 — 生成 Markdown 报告
python src/main.py ./my-project

# 生成 HTML 报告（含语法高亮）
python src/main.py ./my-project -f html

# 生成纯文本报告
python src/main.py ./my-project -f text

# 输出到标准输出（管道友好）
python src/main.py ./my-project --stdout

# 指定输出文件路径
python src/main.py ./my-project -o ./reports/project.md

# 仅包含特定文件类型
python src/main.py ./my-project --ext .py .ts .js

# 排除额外目录
python src/main.py ./my-project --exclude-dir tests docs

# 在目录树中显示文件大小
python src/main.py ./my-project --show-sizes

# 包含隐藏文件
python src/main.py ./my-project --include-hidden

# 设置最大文件大小（默认：5MB）
python src/main.py ./my-project --max-size 1048576
```

### 💡 设计思路

CodePack 遵循以下设计原则：

1. **零外部依赖** — 无需安装任何外部包，任何 Python 3.8+ 环境即可运行
2. **智能默认值** — 开箱即用的合理默认配置，适用于大多数项目
3. **精美输出** — HTML 报告采用现代暗色主题，内置语法高亮
4. **高度可配置** — 高级用户可自定义过滤和输出的每个细节
5. **高效快速** — 高效的文件扫描和处理，优雅处理大型项目

### 🤝 贡献指南

欢迎贡献！请遵循以下步骤：

1. Fork 本仓库
2. 创建功能分支（`git checkout -b feat/amazing-feature`）
3. 提交更改（`git commit -m 'feat: add amazing feature'`）
4. 推送分支（`git push origin feat/amazing-feature`）
5. 发起 Pull Request

### 📄 开源协议

本项目基于 MIT 协议开源 — 详见 [LICENSE](LICENSE) 文件。

---

## 繁體中文

### 🎉 專案介紹

**CodePack** 是一款輕量級命令列工具，能夠將整個專案的原始碼智慧打包為單一、格式精美的報告檔案。它自動偵測技術棧、分析程式碼統計資訊、生成目錄樹，並支援輸出為 **Markdown**、**HTML**（含語法高亮）或**純文字**格式。

**為什麼選擇 CodePack？**
- 🤖 將專案上下文打包為單一檔案，方便分享給 AI 程式設計助手
- 📋 生成包含程式碼統計的專案文件
- 🔍 快速審查專案結構和程式碼分佈
- 📤 建立可攜式的程式碼快照，用於審查或歸檔

### ✨ 核心特性

- 🔍 **自動技術偵測** — 識別程式語言、框架、工具和套件管理器
- 📊 **程式碼統計分析** — 程式碼行數、註解行、空行、複雜度評分
- 📈 **語言分佈圖** — 可視化柱狀圖展示各語言程式碼佔比
- 🌳 **目錄樹生成** — 清晰可讀的目錄結構視覺化
- 📝 **多格式輸出** — Markdown、HTML（含語法高亮）、純文字
- 🎨 **精美 HTML 報告** — 暗色主題、語法高亮、響應式設計
- 🧹 **智慧過濾** — 自動排除依賴、二進位檔案、快取、IDE 設定
- ⚙️ **高度可配置** — 自訂包含/排除規則、檔案大小限制、深度控制
- 🚀 **零外部依賴** — 僅使用 Python 標準函式庫
- 💻 **跨平台相容** — 支援 Windows、macOS、Linux
- 📤 **管道友好** — 支援 stdout 輸出，方便管道操作

### 🚀 快速開始

**環境要求：** Python 3.8+

```bash
# 克隆儲存庫
git clone https://github.com/gitstq/CodePack.git
cd CodePack

# 對任意專案執行 CodePack
python src/main.py /path/to/your/project

# 或安裝後全域使用
pip install -e .
codepack /path/to/your/project
```

### 📖 詳細使用指南

```bash
# 基礎用法 — 生成 Markdown 報告
python src/main.py ./my-project

# 生成 HTML 報告（含語法高亮）
python src/main.py ./my-project -f html

# 生成純文字報告
python src/main.py ./my-project -f text

# 輸出到標準輸出（管道友好）
python src/main.py ./my-project --stdout

# 指定輸出檔案路徑
python src/main.py ./my-project -o ./reports/project.md

# 僅包含特定檔案類型
python src/main.py ./my-project --ext .py .ts .js

# 排除額外目錄
python src/main.py ./my-project --exclude-dir tests docs

# 在目錄樹中顯示檔案大小
python src/main.py ./my-project --show-sizes

# 包含隱藏檔案
python src/main.py ./my-project --include-hidden

# 設定最大檔案大小（預設：5MB）
python src/main.py ./my-project --max-size 1048576
```

### 💡 設計理念

CodePack 遵循以下設計原則：

1. **零外部依賴** — 無需安裝任何外部套件，任何 Python 3.8+ 環境即可執行
2. **智慧預設值** — 開箱即用的合理預設配置，適用於大多數專案
3. **精美輸出** — HTML 報告採用現代暗色主題，內建語法高亮
4. **高度可配置** — 進階使用者可自訂過濾和輸出的每個細節
5. **高效快速** — 高效的檔案掃描和處理，優雅處理大型專案

### 🤝 貢獻指南

歡迎貢獻！請遵循以下步驟：

1. Fork 本儲存庫
2. 建立功能分支（`git checkout -b feat/amazing-feature`）
3. 提交變更（`git commit -m 'feat: add amazing feature'`）
4. 推送分支（`git push origin feat/amazing-feature`）
5. 發起 Pull Request

### 📄 開源協議

本專案基於 MIT 協議開源 — 詳見 [LICENSE](LICENSE) 檔案。
