<div align="center">

# 🛡️ GitCommitGuard

**Intelligent Git Commit Quality Guardian**

*智能Git提交规范检查与代码质量门禁工具*

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Version](https://img.shields.io/badge/Version-1.0.0-orange.svg)]()
[![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-brightgreen.svg)]()

[English](#english) | [简体中文](#简体中文) | [繁體中文](#繁體中文)

</div>

---

<a name="english"></a>
## 🎉 Introduction

**GitCommitGuard** is a lightweight, zero-dependency CLI tool designed to enforce Git commit conventions, analyze code change quality, and provide pre-commit gatekeeping for your development workflow.

### 🌟 Why GitCommitGuard?

- **🚀 Zero Dependencies**: Pure Python implementation, no external packages required
- **📝 Conventional Commits**: Full support for Conventional Commits specification
- **🔧 Highly Configurable**: Flexible configuration via INI/TOML files
- **🎨 Beautiful Output**: Colored terminal output with JSON support
- **⚡ Git Hook Integration**: Easy installation of commit-msg and pre-commit hooks
- **🔍 Code Quality Analysis**: Detects debug statements, merge conflicts, and large commits
- **🌍 Multi-language Support**: Works with commit messages in any language

### ✨ Core Features

| Feature | Description |
|---------|-------------|
| ✅ **Commit Validation** | Validates conventional commit format (type, scope, subject) |
| 📏 **Length Checking** | Enforces subject/body line length limits |
| 🔍 **Quality Analysis** | Detects debug code, merge conflicts, large commits |
| 🪝 **Git Hooks** | Automatic installation of commit-msg and pre-commit hooks |
| 📊 **Statistics** | Shows detailed change statistics (files, additions, deletions) |
| 🎨 **Colored Output** | Beautiful terminal output with color coding |
| 📄 **JSON Reports** | Machine-readable JSON output for CI/CD integration |
| ⚙️ **Flexible Config** | INI, TOML, or pyproject.toml configuration |

---

## 🚀 Quick Start

### Requirements

- **Python**: 3.8 or higher
- **Git**: Any version

### Installation

#### Option 1: Direct Download

```bash
# Clone the repository
git clone https://github.com/gitstq/GitCommitGuard.git
cd GitCommitGuard

# Make it executable
chmod +x gitcommitguard.py

# Create a symlink (optional)
sudo ln -s $(pwd)/gitcommitguard.py /usr/local/bin/gitcommitguard
```

#### Option 2: pip Install

```bash
pip install gitcommitguard
```

#### Option 3: Copy Single File

```bash
# Just copy the single Python file
curl -O https://raw.githubusercontent.com/gitstq/GitCommitGuard/main/gitcommitguard.py
chmod +x gitcommitguard.py
```

### Basic Usage

```bash
# Check a commit message
gitcommitguard check -m "feat: add user authentication"

# Check the last commit
gitcommitguard check

# Check with staged changes analysis
gitcommitguard check --staged

# Output as JSON
gitcommitguard check --json

# Install git hook
gitcommitguard install-hook
```

---

## 📖 Detailed Usage Guide

### Commit Message Validation

GitCommitGuard validates commit messages against the [Conventional Commits](https://www.conventionalcommits.org/) specification:

```bash
# Valid commit message
gitcommitguard check -m "feat(auth): add OAuth2 login support"

# Invalid commit message (will report errors)
gitcommitguard check -m "fixed some bugs"
```

### Supported Commit Types

| Type | Description |
|------|-------------|
| `feat` | ✨ New feature |
| `fix` | 🐛 Bug fix |
| `docs` | 📚 Documentation changes |
| `style` | 💎 Code style changes (formatting, semicolons, etc.) |
| `refactor` | ♻️ Code refactoring |
| `perf` | ⚡ Performance improvements |
| `test` | ✅ Adding or updating tests |
| `chore` | 🔧 Build process or auxiliary tool changes |
| `ci` | 🔄 CI/CD changes |
| `build` | 📦 Build system changes |
| `revert` | ⏪ Reverting changes |

### Configuration

Create a `.gitcommitguardrc` file in your project root:

```ini
[general]
strict_mode = false
max_subject_length = 72
max_body_line_length = 100
require_scope = false
require_body = false

[types]
allowed_types = feat,fix,docs,style,refactor,perf,test,chore,ci,build,revert

[rules]
subject_min_length = 10
check_trailing_period = true

[quality]
max_files_per_commit = 50
max_changes_per_commit = 1000
check_merge_conflicts = true
check_debug_statements = true
```

Or use `pyproject.toml`:

```toml
[tool.gitcommitguard.general]
strict_mode = false
max_subject_length = 72
```

### Git Hooks Integration

Install the commit-msg hook to validate commits automatically:

```bash
# Install commit-msg hook
gitcommitguard install-hook --type commit-msg

# Install pre-commit hook
gitcommitguard install-hook --type pre-commit

# Uninstall hooks
gitcommitguard uninstall-hook --type commit-msg
```

---

## 💡 Design Philosophy

GitCommitGuard was designed with these principles:

1. **Zero Dependencies**: No pip install required, works on any system with Python 3.8+
2. **Single File**: Entire tool in one Python file for easy distribution
3. **Convention over Configuration**: Works out of the box with sensible defaults
4. **Developer Experience**: Beautiful, informative output with actionable feedback
5. **CI/CD Ready**: JSON output for easy integration with automated pipelines

### Future Roadmap

- [ ] AI-powered commit message suggestions
- [ ] Integration with popular Git hosting platforms
- [ ] Custom rule plugins
- [ ] Web dashboard for team analytics
- [ ] VS Code extension

---

## 📦 Packaging & Deployment

### Build from Source

```bash
# Clone repository
git clone https://github.com/gitstq/GitCommitGuard.git
cd GitCommitGuard

# Build package
python setup.py sdist bdist_wheel

# Install locally
pip install -e .
```

### Run Tests

```bash
# Test the tool
python gitcommitguard.py check -m "feat: test message"

# Test with different messages
python gitcommitguard.py check -m "fix: correct calculation error"
python gitcommitguard.py check -m "docs: update README"
```

---

## 🤝 Contributing

We welcome contributions! Please follow these guidelines:

1. **Fork** the repository
2. **Create** a feature branch (`git checkout -b feature/amazing-feature`)
3. **Commit** your changes using conventional commits
4. **Push** to the branch (`git push origin feature/amazing-feature`)
5. **Open** a Pull Request

### Commit Message Format

```
<type>(<scope>): <subject>

<body>

<footer>
```

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

<a name="简体中文"></a>
## 🎉 项目介绍

**GitCommitGuard** 是一款轻量级、零依赖的CLI工具，专为规范Git提交信息、分析代码变更质量和提供提交前门禁而设计。

### 🌟 为什么选择GitCommitGuard？

- **🚀 零依赖**: 纯Python实现，无需安装任何外部包
- **📝 规范提交**: 完整支持Conventional Commits规范
- **🔧 高度可配置**: 通过INI/TOML文件灵活配置
- **🎨 美观输出**: 彩色终端输出，支持JSON格式
- **⚡ Git钩子集成**: 轻松安装commit-msg和pre-commit钩子
- **🔍 代码质量分析**: 检测调试语句、合并冲突和大提交
- **🌍 多语言支持**: 支持任何语言的提交信息

### ✨ 核心特性

| 特性 | 描述 |
|------|-------------|
| ✅ **提交验证** | 验证规范提交格式（类型、范围、主题） |
| 📏 **长度检查** | 强制执行主题/正文行长度限制 |
| 🔍 **质量分析** | 检测调试代码、合并冲突、大提交 |
| 🪝 **Git钩子** | 自动安装commit-msg和pre-commit钩子 |
| 📊 **统计信息** | 显示详细的变更统计（文件、添加、删除） |
| 🎨 **彩色输出** | 带颜色编码的美观终端输出 |
| 📄 **JSON报告** | 机器可读的JSON输出，便于CI/CD集成 |
| ⚙️ **灵活配置** | 支持INI、TOML或pyproject.toml配置 |

---

## 🚀 快速开始

### 环境要求

- **Python**: 3.8或更高版本
- **Git**: 任意版本

### 安装方法

#### 方式1: 直接下载

```bash
# 克隆仓库
git clone https://github.com/gitstq/GitCommitGuard.git
cd GitCommitGuard

# 设置可执行权限
chmod +x gitcommitguard.py

# 创建软链接（可选）
sudo ln -s $(pwd)/gitcommitguard.py /usr/local/bin/gitcommitguard
```

#### 方式2: pip安装

```bash
pip install gitcommitguard
```

#### 方式3: 复制单文件

```bash
# 只需复制单个Python文件
curl -O https://raw.githubusercontent.com/gitstq/GitCommitGuard/main/gitcommitguard.py
chmod +x gitcommitguard.py
```

### 基本用法

```bash
# 检查提交信息
gitcommitguard check -m "feat: 添加用户认证功能"

# 检查最后一次提交
gitcommitguard check

# 检查暂存区变更分析
gitcommitguard check --staged

# 输出JSON格式
gitcommitguard check --json

# 安装git钩子
gitcommitguard install-hook
```

---

## 📖 详细使用指南

### 提交信息验证

GitCommitGuard根据[Conventional Commits](https://www.conventionalcommits.org/)规范验证提交信息：

```bash
# 有效的提交信息
gitcommitguard check -m "feat(auth): 添加OAuth2登录支持"

# 无效的提交信息（将报告错误）
gitcommitguard check -m "修复了一些bug"
```

### 支持的提交类型

| 类型 | 描述 |
|------|-------------|
| `feat` | ✨ 新功能 |
| `fix` | 🐛 Bug修复 |
| `docs` | 📚 文档变更 |
| `style` | 💎 代码格式变更（格式化、分号等） |
| `refactor` | ♻️ 代码重构 |
| `perf` | ⚡ 性能优化 |
| `test` | ✅ 添加或更新测试 |
| `chore` | 🔧 构建过程或辅助工具变更 |
| `ci` | 🔄 CI/CD变更 |
| `build` | 📦 构建系统变更 |
| `revert` | ⏪ 回退变更 |

### 配置说明

在项目根目录创建 `.gitcommitguardrc` 文件：

```ini
[general]
strict_mode = false
max_subject_length = 72
max_body_line_length = 100
require_scope = false
require_body = false

[types]
allowed_types = feat,fix,docs,style,refactor,perf,test,chore,ci,build,revert

[rules]
subject_min_length = 10
check_trailing_period = true

[quality]
max_files_per_commit = 50
max_changes_per_commit = 1000
check_merge_conflicts = true
check_debug_statements = true
```

或使用 `pyproject.toml`：

```toml
[tool.gitcommitguard.general]
strict_mode = false
max_subject_length = 72
```

### Git钩子集成

安装commit-msg钩子以自动验证提交：

```bash
# 安装commit-msg钩子
gitcommitguard install-hook --type commit-msg

# 安装pre-commit钩子
gitcommitguard install-hook --type pre-commit

# 卸载钩子
gitcommitguard uninstall-hook --type commit-msg
```

---

## 💡 设计理念

GitCommitGuard遵循以下设计原则：

1. **零依赖**: 无需pip安装，任何装有Python 3.8+的系统都能运行
2. **单文件**: 整个工具集成在一个Python文件中，便于分发
3. **约定优于配置**: 开箱即用，提供合理的默认配置
4. **开发者体验**: 美观、信息丰富的输出，提供可操作的反馈
5. **CI/CD就绪**: JSON输出便于与自动化流水线集成

### 未来规划

- [ ] AI驱动的提交信息建议
- [ ] 与主流Git托管平台集成
- [ ] 自定义规则插件
- [ ] 团队分析Web仪表盘
- [ ] VS Code扩展

---

## 📦 打包与部署

### 从源码构建

```bash
# 克隆仓库
git clone https://github.com/gitstq/GitCommitGuard.git
cd GitCommitGuard

# 构建包
python setup.py sdist bdist_wheel

# 本地安装
pip install -e .
```

### 运行测试

```bash
# 测试工具
python gitcommitguard.py check -m "feat: 测试信息"

# 测试不同信息
python gitcommitguard.py check -m "fix: 修正计算错误"
python gitcommitguard.py check -m "docs: 更新README"
```

---

## 🤝 贡献指南

我们欢迎贡献！请遵循以下指南：

1. **Fork** 仓库
2. **创建** 功能分支 (`git checkout -b feature/amazing-feature`)
3. **提交** 变更（使用规范提交格式）
4. **推送** 到分支 (`git push origin feature/amazing-feature`)
5. **创建** Pull Request

### 提交信息格式

```
<类型>(<范围>): <主题>

<正文>

<脚注>
```

---

## 📄 开源协议

本项目采用MIT协议开源 - 详见 [LICENSE](LICENSE) 文件。

---

<a name="繁體中文"></a>
## 🎉 專案介紹

**GitCommitGuard** 是一款輕量級、零依賴的CLI工具，專為規範Git提交訊息、分析程式碼變更品質和提供提交前門禁而設計。

### 🌟 為什麼選擇GitCommitGuard？

- **🚀 零依賴**: 純Python實作，無需安裝任何外部套件
- **📝 規範提交**: 完整支援Conventional Commits規範
- **🔧 高度可配置**: 透過INI/TOML檔案靈活配置
- **🎨 美觀輸出**: 彩色終端輸出，支援JSON格式
- **⚡ Git鉤子整合**: 輕鬆安裝commit-msg和pre-commit鉤子
- **🔍 程式碼品質分析**: 檢測除錯語句、合併衝突和大提交
- **🌍 多語言支援**: 支援任何語言的提交訊息

### ✨ 核心特性

| 特性 | 描述 |
|------|-------------|
| ✅ **提交驗證** | 驗證規範提交格式（類型、範圍、主題） |
| 📏 **長度檢查** | 強制執行主題/正文行長度限制 |
| 🔍 **品質分析** | 檢測除錯程式碼、合併衝突、大提交 |
| 🪝 **Git鉤子** | 自動安裝commit-msg和pre-commit鉤子 |
| 📊 **統計資訊** | 顯示詳細的變更統計（檔案、新增、刪除） |
| 🎨 **彩色輸出** | 帶顏色編碼的美觀終端輸出 |
| 📄 **JSON報告** | 機器可讀的JSON輸出，便於CI/CD整合 |
| ⚙️ **靈活配置** | 支援INI、TOML或pyproject.toml配置 |

---

## 🚀 快速開始

### 環境要求

- **Python**: 3.8或更高版本
- **Git**: 任意版本

### 安裝方法

#### 方式1: 直接下載

```bash
# 克隆倉庫
git clone https://github.com/gitstq/GitCommitGuard.git
cd GitCommitGuard

# 設定可執行權限
chmod +x gitcommitguard.py

# 建立軟連結（可選）
sudo ln -s $(pwd)/gitcommitguard.py /usr/local/bin/gitcommitguard
```

#### 方式2: pip安裝

```bash
pip install gitcommitguard
```

#### 方式3: 複製單檔案

```bash
# 只需複製單個Python檔案
curl -O https://raw.githubusercontent.com/gitstq/GitCommitGuard/main/gitcommitguard.py
chmod +x gitcommitguard.py
```

### 基本用法

```bash
# 檢查提交訊息
gitcommitguard check -m "feat: 新增使用者認證功能"

# 檢查最後一次提交
gitcommitguard check

# 檢查暫存區變更分析
gitcommitguard check --staged

# 輸出JSON格式
gitcommitguard check --json

# 安裝git鉤子
gitcommitguard install-hook
```

---

## 📖 詳細使用指南

### 提交訊息驗證

GitCommitGuard根據[Conventional Commits](https://www.conventionalcommits.org/)規範驗證提交訊息：

```bash
# 有效的提交訊息
gitcommitguard check -m "feat(auth): 新增OAuth2登入支援"

# 無效的提交訊息（將報告錯誤）
gitcommitguard check -m "修復了一些bug"
```

### 支援的提交類型

| 類型 | 描述 |
|------|-------------|
| `feat` | ✨ 新功能 |
| `fix` | 🐛 Bug修復 |
| `docs` | 📚 文件變更 |
| `style` | 💎 程式碼格式變更（格式化、分號等） |
| `refactor` | ♻️ 程式碼重構 |
| `perf` | ⚡ 效能優化 |
| `test` | ✅ 新增或更新測試 |
| `chore` | 🔧 建置流程或輔助工具變更 |
| `ci` | 🔄 CI/CD變更 |
| `build` | 📦 建置系統變更 |
| `revert` | ⏪ 回退變更 |

### 配置說明

在專案根目錄建立 `.gitcommitguardrc` 檔案：

```ini
[general]
strict_mode = false
max_subject_length = 72
max_body_line_length = 100
require_scope = false
require_body = false

[types]
allowed_types = feat,fix,docs,style,refactor,perf,test,chore,ci,build,revert

[rules]
subject_min_length = 10
check_trailing_period = true

[quality]
max_files_per_commit = 50
max_changes_per_commit = 1000
check_merge_conflicts = true
check_debug_statements = true
```

或使用 `pyproject.toml`：

```toml
[tool.gitcommitguard.general]
strict_mode = false
max_subject_length = 72
```

### Git鉤子整合

安裝commit-msg鉤子以自動驗證提交：

```bash
# 安裝commit-msg鉤子
gitcommitguard install-hook --type commit-msg

# 安裝pre-commit鉤子
gitcommitguard install-hook --type pre-commit

# 解除安裝鉤子
gitcommitguard uninstall-hook --type commit-msg
```

---

## 💡 設計理念

GitCommitGuard遵循以下設計原則：

1. **零依賴**: 無需pip安裝，任何裝有Python 3.8+的系統都能執行
2. **單檔案**: 整個工具整合在一個Python檔案中，便於分發
3. **約定優於配置**: 開箱即用，提供合理的預設配置
4. **開發者體驗**: 美觀、資訊豐富的輸出，提供可操作的回饋
5. **CI/CD就緒**: JSON輸出便於與自動化流水線整合

### 未來規劃

- [ ] AI驅動的提交訊息建議
- [ ] 與主流Git託管平台整合
- [ ] 自訂規則外掛程式
- [ ] 團隊分析Web儀表板
- [ ] VS Code擴充功能

---

## 📦 打包與部署

### 從原始碼建置

```bash
# 克隆倉庫
git clone https://github.com/gitstq/GitCommitGuard.git
cd GitCommitGuard

# 建置套件
python setup.py sdist bdist_wheel

# 本地安裝
pip install -e .
```

### 執行測試

```bash
# 測試工具
python gitcommitguard.py check -m "feat: 測試訊息"

# 測試不同訊息
python gitcommitguard.py check -m "fix: 修正計算錯誤"
python gitcommitguard.py check -m "docs: 更新README"
```

---

## 🤝 貢獻指南

我們歡迎貢獻！請遵循以下指南：

1. **Fork** 倉庫
2. **建立** 功能分支 (`git checkout -b feature/amazing-feature`)
3. **提交** 變更（使用規範提交格式）
4. **推送** 到分支 (`git push origin feature/amazing-feature`)
5. **建立** Pull Request

### 提交訊息格式

```
<類型>(<範圍>): <主題>

<正文>

<腳註>
```

---

## 📄 開源授權

本專案採用MIT授權開源 - 詳見 [LICENSE](LICENSE) 檔案。

---

<div align="center">

**Made with ❤️ by GitCommitGuard Team**

[⬆ Back to Top](#-gitcommitguard)

</div>
