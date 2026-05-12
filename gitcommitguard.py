#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GitCommitGuard - Intelligent Git Commit Quality Guardian
智能Git提交规范检查与代码质量门禁工具

A lightweight, zero-dependency CLI tool for enforcing Git commit conventions,
analyzing code changes quality, and providing pre-commit gatekeeping.

Author: GitCommitGuard Team
License: MIT
Version: 1.0.0
"""

import argparse
import configparser
import json
import os
import re
import subprocess
import sys
from dataclasses import dataclass, field
from enum import Enum
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any


__version__ = "1.0.0"
__author__ = "GitCommitGuard Team"


class CommitType(Enum):
    """Standard commit types based on Conventional Commits."""
    FEAT = "feat"
    FIX = "fix"
    DOCS = "docs"
    STYLE = "style"
    REFACTOR = "refactor"
    PERF = "perf"
    TEST = "test"
    CHORE = "chore"
    CI = "ci"
    BUILD = "build"
    REVERT = "revert"


class Severity(Enum):
    """Issue severity levels."""
    ERROR = "error"
    WARNING = "warning"
    INFO = "info"


@dataclass
class CommitIssue:
    """Represents a commit quality issue."""
    severity: Severity
    code: str
    message: str
    line: int = 0
    column: int = 0


@dataclass
class CommitInfo:
    """Parsed commit information."""
    raw_message: str
    type: Optional[str] = None
    scope: Optional[str] = None
    is_breaking: bool = False
    subject: str = ""
    body: str = ""
    footer: str = ""
    issues: List[CommitIssue] = field(default_factory=list)


@dataclass
class FileChange:
    """Represents a file change in a commit."""
    path: str
    change_type: str  # added, modified, deleted, renamed
    additions: int = 0
    deletions: int = 0


@dataclass
class ChangeStats:
    """Statistics about code changes."""
    total_files: int = 0
    total_additions: int = 0
    total_deletions: int = 0
    file_changes: List[FileChange] = field(default_factory=list)


class Colors:
    """Terminal color codes."""
    RED = '\033[91m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    MAGENTA = '\033[95m'
    CYAN = '\033[96m'
    WHITE = '\033[97m'
    BOLD = '\033[1m'
    RESET = '\033[0m'

    @classmethod
    def disable(cls):
        """Disable colors for non-TTY output."""
        cls.RED = cls.GREEN = cls.YELLOW = cls.BLUE = ''
        cls.MAGENTA = cls.CYAN = cls.WHITE = cls.BOLD = cls.RESET = ''


class Config:
    """Configuration manager for GitCommitGuard."""
    
    DEFAULT_CONFIG = {
        'general': {
            'strict_mode': 'false',
            'max_subject_length': '72',
            'max_body_line_length': '100',
            'require_scope': 'false',
            'require_body': 'false',
            'require_footer': 'false',
            'check_signed_off': 'false',
        },
        'types': {
            'allowed_types': 'feat,fix,docs,style,refactor,perf,test,chore,ci,build,revert',
        },
        'scopes': {
            'allowed_scopes': '',
            'require_specific_scope': 'false',
        },
        'rules': {
            'subject_min_length': '10',
            'subject_max_length': '72',
            'body_min_length': '0',
            'check_trailing_period': 'true',
            'check_capitalized_subject': 'false',
            'check_imperative_mood': 'false',
        },
        'quality': {
            'max_files_per_commit': '50',
            'max_changes_per_commit': '1000',
            'warn_large_commits': 'true',
            'check_merge_conflicts': 'true',
            'check_debug_statements': 'true',
        }
    }
    
    def __init__(self, config_path: Optional[str] = None):
        self.config = configparser.ConfigParser()
        self._load_defaults()
        
        if config_path and os.path.exists(config_path):
            self.config.read(config_path)
        else:
            self._load_project_config()
    
    def _load_defaults(self):
        """Load default configuration."""
        for section, options in self.DEFAULT_CONFIG.items():
            self.config.add_section(section)
            for key, value in options.items():
                self.config.set(section, key, value)
    
    def _load_project_config(self):
        """Load configuration from project root."""
        possible_paths = [
            '.gitcommitguardrc',
            '.gitcommitguard.ini',
            'pyproject.toml',
            'setup.cfg',
        ]
        
        for path in possible_paths:
            if os.path.exists(path):
                if path.endswith('.toml'):
                    self._parse_toml_config(path)
                elif path.endswith('.cfg'):
                    self.config.read(path)
                else:
                    self.config.read(path)
                break
    
    def _parse_toml_config(self, path: str):
        """Parse TOML configuration file."""
        try:
            import tomllib
            with open(path, 'rb') as f:
                data = tomllib.load(f)
                if 'tool' in data and 'gitcommitguard' in data['tool']:
                    gc_config = data['tool']['gitcommitguard']
                    for section, options in gc_config.items():
                        if not self.config.has_section(section):
                            self.config.add_section(section)
                        for key, value in options.items():
                            self.config.set(section, key, str(value))
        except ImportError:
            pass
    
    def get(self, section: str, key: str, fallback: Any = None) -> str:
        """Get configuration value."""
        return self.config.get(section, key, fallback=fallback)
    
    def getboolean(self, section: str, key: str, fallback: bool = False) -> bool:
        """Get boolean configuration value."""
        return self.config.getboolean(section, key, fallback=fallback)
    
    def getint(self, section: str, key: str, fallback: int = 0) -> int:
        """Get integer configuration value."""
        return self.config.getint(section, key, fallback=fallback)
    
    def getlist(self, section: str, key: str) -> List[str]:
        """Get list configuration value."""
        value = self.get(section, key, '')
        return [item.strip() for item in value.split(',') if item.strip()]


class GitHelper:
    """Helper class for Git operations."""
    
    @staticmethod
    def run_git_command(args: List[str], cwd: Optional[str] = None) -> Tuple[int, str, str]:
        """Run a git command and return exit code, stdout, stderr."""
        try:
            result = subprocess.run(
                ['git'] + args,
                cwd=cwd,
                capture_output=True,
                text=True,
                encoding='utf-8',
                errors='replace'
            )
            return result.returncode, result.stdout, result.stderr
        except FileNotFoundError:
            return 1, "", "Git command not found"
        except Exception as e:
            return 1, "", str(e)
    
    @staticmethod
    def is_git_repository(path: Optional[str] = None) -> bool:
        """Check if the current directory is a git repository."""
        code, _, _ = GitHelper.run_git_command(['rev-parse', '--git-dir'], cwd=path)
        return code == 0
    
    @staticmethod
    def get_last_commit_message(path: Optional[str] = None) -> str:
        """Get the last commit message."""
        code, stdout, _ = GitHelper.run_git_command(
            ['log', '-1', '--pretty=%B'], cwd=path
        )
        return stdout.strip() if code == 0 else ""
    
    @staticmethod
    def get_staged_changes(path: Optional[str] = None) -> ChangeStats:
        """Get statistics about staged changes."""
        stats = ChangeStats()
        
        # Get diff stats
        code, stdout, _ = GitHelper.run_git_command(
            ['diff', '--cached', '--numstat'], cwd=path
        )
        
        if code != 0:
            return stats
        
        for line in stdout.strip().split('\n'):
            if not line:
                continue
            parts = line.split('\t')
            if len(parts) >= 3:
                try:
                    additions = int(parts[0]) if parts[0] != '-' else 0
                    deletions = int(parts[1]) if parts[1] != '-' else 0
                    file_path = parts[2]
                    
                    change = FileChange(
                        path=file_path,
                        change_type='modified',
                        additions=additions,
                        deletions=deletions
                    )
                    stats.file_changes.append(change)
                    stats.total_additions += additions
                    stats.total_deletions += deletions
                except ValueError:
                    continue
        
        stats.total_files = len(stats.file_changes)
        return stats
    
    @staticmethod
    def get_staged_files(path: Optional[str] = None) -> List[str]:
        """Get list of staged files."""
        code, stdout, _ = GitHelper.run_git_command(
            ['diff', '--cached', '--name-only'], cwd=path
        )
        return [f.strip() for f in stdout.strip().split('\n') if f.strip()]
    
    @staticmethod
    def check_merge_conflicts(path: Optional[str] = None) -> List[str]:
        """Check for merge conflict markers in staged files."""
        conflicts = []
        files = GitHelper.get_staged_files(path)
        
        for file_path in files:
            code, stdout, _ = GitHelper.run_git_command(
                ['show', f':{file_path}'], cwd=path
            )
            if code == 0:
                content = stdout
                if '<<<<<<<' in content and '=======' in content and '>>>>>>>' in content:
                    conflicts.append(file_path)
        
        return conflicts


class CommitParser:
    """Parser for conventional commit messages."""
    
    # Regex patterns for parsing
    CONVENTIONAL_COMMIT_PATTERN = re.compile(
        r'^(?P<type>feat|fix|docs|style|refactor|perf|test|chore|ci|build|revert)'
        r'(?:\((?P<scope>[^)]+)\))?'
        r'(?P<breaking>!)?:\s*'
        r'(?P<subject>.+)$',
        re.MULTILINE
    )
    
    BREAKING_CHANGE_PATTERN = re.compile(
        r'BREAKING CHANGE[\s:]*(.*)$',
        re.MULTILINE | re.IGNORECASE
    )
    
    FOOTER_PATTERN = re.compile(
        r'^(?P<token>[\w-]+|BREAKING CHANGE)[\s:]*(?P<value>.*)$',
        re.MULTILINE
    )
    
    DEBUG_PATTERNS = [
        re.compile(r'console\.log\s*\('),
        re.compile(r'print\s*\('),
        re.compile(r'debugger\s*;'),
        re.compile(r'import\s+pdb'),
        re.compile(r'pdb\.set_trace\s*\('),
        re.compile(r'breakpoint\s*\('),
    ]
    
    def __init__(self, config: Config):
        self.config = config
    
    def parse(self, message: str) -> CommitInfo:
        """Parse a commit message into structured components."""
        info = CommitInfo(raw_message=message)
        
        lines = message.split('\n')
        if not lines:
            return info
        
        # Parse subject line
        subject_line = lines[0]
        match = self.CONVENTIONAL_COMMIT_PATTERN.match(subject_line)
        
        if match:
            info.type = match.group('type')
            info.scope = match.group('scope')
            info.is_breaking = match.group('breaking') == '!'
            info.subject = match.group('subject')
        else:
            info.subject = subject_line
        
        # Parse body and footer
        if len(lines) > 1:
            # Skip empty line after subject
            body_start = 1
            if lines[1].strip() == '':
                body_start = 2
            
            # Separate body from footer
            body_lines = []
            footer_lines = []
            in_footer = False
            
            for i, line in enumerate(lines[body_start:], start=body_start):
                if self.FOOTER_PATTERN.match(line) or self.BREAKING_CHANGE_PATTERN.match(line):
                    in_footer = True
                
                if in_footer:
                    footer_lines.append(line)
                else:
                    body_lines.append(line)
            
            info.body = '\n'.join(body_lines).strip()
            info.footer = '\n'.join(footer_lines).strip()
            
            # Check for breaking change in footer
            if self.BREAKING_CHANGE_PATTERN.search(info.footer):
                info.is_breaking = True
        
        return info
    
    def validate(self, info: CommitInfo) -> List[CommitIssue]:
        """Validate a parsed commit message."""
        issues = []
        
        # Check conventional commit format
        if not info.type:
            issues.append(CommitIssue(
                severity=Severity.ERROR if self.config.getboolean('general', 'strict_mode') else Severity.WARNING,
                code='GC001',
                message='Commit message does not follow conventional commit format',
                line=1
            ))
        else:
            # Validate commit type
            allowed_types = self.config.getlist('types', 'allowed_types')
            if allowed_types and info.type not in allowed_types:
                issues.append(CommitIssue(
                    severity=Severity.ERROR,
                    code='GC002',
                    message=f"Invalid commit type '{info.type}'. Allowed: {', '.join(allowed_types)}",
                    line=1
                ))
        
        # Validate scope
        if self.config.getboolean('general', 'require_scope') and not info.scope:
            issues.append(CommitIssue(
                severity=Severity.ERROR,
                code='GC003',
                message='Commit scope is required but missing',
                line=1
            ))
        
        if info.scope:
            allowed_scopes = self.config.getlist('scopes', 'allowed_scopes')
            if allowed_scopes and info.scope not in allowed_scopes:
                issues.append(CommitIssue(
                    severity=Severity.ERROR,
                    code='GC004',
                    message=f"Invalid scope '{info.scope}'. Allowed: {', '.join(allowed_scopes)}",
                    line=1
                ))
        
        # Validate subject
        subject_min = self.config.getint('rules', 'subject_min_length')
        subject_max = self.config.getint('rules', 'subject_max_length')
        
        if len(info.subject) < subject_min:
            issues.append(CommitIssue(
                severity=Severity.ERROR,
                code='GC005',
                message=f"Subject too short ({len(info.subject)} chars). Minimum: {subject_min}",
                line=1
            ))
        
        if len(info.subject) > subject_max:
            issues.append(CommitIssue(
                severity=Severity.ERROR,
                code='GC006',
                message=f"Subject too long ({len(info.subject)} chars). Maximum: {subject_max}",
                line=1
            ))
        
        # Check trailing period
        if self.config.getboolean('rules', 'check_trailing_period') and info.subject.endswith('.'):
            issues.append(CommitIssue(
                severity=Severity.WARNING,
                code='GC007',
                message='Subject should not end with a period',
                line=1
            ))
        
        # Check capitalized subject
        if self.config.getboolean('rules', 'check_capitalized_subject'):
            if info.subject and info.subject[0].isupper():
                issues.append(CommitIssue(
                    severity=Severity.WARNING,
                    code='GC008',
                    message='Subject should not start with capital letter',
                    line=1
                ))
        
        # Validate body
        if self.config.getboolean('general', 'require_body') and not info.body:
            issues.append(CommitIssue(
                severity=Severity.ERROR,
                code='GC009',
                message='Commit body is required but missing',
                line=2
            ))
        
        if info.body:
            body_min = self.config.getint('rules', 'body_min_length')
            if len(info.body) < body_min:
                issues.append(CommitIssue(
                    severity=Severity.WARNING,
                    code='GC010',
                    message=f"Body too short ({len(info.body)} chars). Minimum: {body_min}",
                    line=2
                ))
            
            # Check body line length
            max_line_length = self.config.getint('general', 'max_body_line_length')
            for i, line in enumerate(info.body.split('\n'), start=2):
                if len(line) > max_line_length:
                    issues.append(CommitIssue(
                        severity=Severity.WARNING,
                        code='GC011',
                        message=f"Body line {i} too long ({len(line)} chars). Maximum: {max_line_length}",
                        line=i
                    ))
        
        # Validate footer
        if self.config.getboolean('general', 'require_footer') and not info.footer:
            issues.append(CommitIssue(
                severity=Severity.ERROR,
                code='GC012',
                message='Commit footer is required but missing',
                line=len(info.raw_message.split('\n'))
            ))
        
        return issues


class ChangeAnalyzer:
    """Analyzer for code changes quality."""
    
    def __init__(self, config: Config):
        self.config = config
    
    def analyze(self, stats: ChangeStats, staged_files: List[str]) -> List[CommitIssue]:
        """Analyze code changes for quality issues."""
        issues = []
        
        # Check for large commits
        max_files = self.config.getint('quality', 'max_files_per_commit')
        max_changes = self.config.getint('quality', 'max_changes_per_commit')
        warn_large = self.config.getboolean('quality', 'warn_large_commits')
        
        if warn_large:
            if stats.total_files > max_files:
                issues.append(CommitIssue(
                    severity=Severity.WARNING,
                    code='GC101',
                    message=f"Large commit: {stats.total_files} files changed. Consider splitting into smaller commits."
                ))
            
            total_changes = stats.total_additions + stats.total_deletions
            if total_changes > max_changes:
                issues.append(CommitIssue(
                    severity=Severity.WARNING,
                    code='GC102',
                    message=f"Large commit: {total_changes} lines changed. Consider splitting into smaller commits."
                ))
        
        # Check for merge conflicts
        if self.config.getboolean('quality', 'check_merge_conflicts'):
            conflicts = GitHelper.check_merge_conflicts()
            if conflicts:
                for conflict_file in conflicts:
                    issues.append(CommitIssue(
                        severity=Severity.ERROR,
                        code='GC103',
                        message=f"Merge conflict markers found in: {conflict_file}"
                    ))
        
        # Check for debug statements
        if self.config.getboolean('quality', 'check_debug_statements'):
            debug_issues = self._check_debug_statements(staged_files)
            issues.extend(debug_issues)
        
        return issues
    
    def _check_debug_statements(self, files: List[str]) -> List[CommitIssue]:
        """Check for debug statements in staged files."""
        issues = []
        parser = CommitParser(self.config)
        
        for file_path in files:
            code, stdout, _ = GitHelper.run_git_command(['show', f':{file_path}'])
            if code != 0:
                continue
            
            content = stdout
            lines = content.split('\n')
            
            for i, line in enumerate(lines, start=1):
                for pattern in parser.DEBUG_PATTERNS:
                    if pattern.search(line):
                        issues.append(CommitIssue(
                            severity=Severity.WARNING,
                            code='GC104',
                            message=f"Potential debug statement in {file_path}:{i}: {line.strip()[:50]}"
                        ))
                        break
        
        return issues


class Reporter:
    """Reporter for generating output in various formats."""
    
    def __init__(self, use_colors: bool = True):
        self.use_colors = use_colors
        if not use_colors:
            Colors.disable()
    
    def print_header(self, text: str):
        """Print a header."""
        print(f"\n{Colors.BOLD}{Colors.CYAN}{text}{Colors.RESET}")
        print(f"{Colors.CYAN}{'=' * len(text)}{Colors.RESET}\n")
    
    def print_success(self, text: str):
        """Print a success message."""
        print(f"{Colors.GREEN}✓{Colors.RESET} {text}")
    
    def print_error(self, text: str):
        """Print an error message."""
        print(f"{Colors.RED}✗{Colors.RESET} {text}")
    
    def print_warning(self, text: str):
        """Print a warning message."""
        print(f"{Colors.YELLOW}⚠{Colors.RESET} {text}")
    
    def print_info(self, text: str):
        """Print an info message."""
        print(f"{Colors.BLUE}ℹ{Colors.RESET} {text}")
    
    def print_issue(self, issue: CommitIssue):
        """Print a single issue."""
        severity_colors = {
            Severity.ERROR: Colors.RED,
            Severity.WARNING: Colors.YELLOW,
            Severity.INFO: Colors.BLUE,
        }
        
        severity_icons = {
            Severity.ERROR: '✗',
            Severity.WARNING: '⚠',
            Severity.INFO: 'ℹ',
        }
        
        color = severity_colors.get(issue.severity, Colors.WHITE)
        icon = severity_icons.get(issue.severity, '?')
        
        location = f" (line {issue.line})" if issue.line > 0 else ""
        print(f"  {color}{icon}{Colors.RESET} [{issue.code}]{location} {issue.message}")
    
    def print_summary(self, errors: int, warnings: int, infos: int):
        """Print a summary of issues."""
        print(f"\n{Colors.BOLD}Summary:{Colors.RESET}")
        if errors > 0:
            print(f"  {Colors.RED}{errors} error(s){Colors.RESET}")
        if warnings > 0:
            print(f"  {Colors.YELLOW}{warnings} warning(s){Colors.RESET}")
        if infos > 0:
            print(f"  {Colors.BLUE}{infos} info(s){Colors.RESET}")
        if errors == 0 and warnings == 0 and infos == 0:
            print(f"  {Colors.GREEN}All checks passed!{Colors.RESET}")
    
    def print_stats(self, stats: ChangeStats):
        """Print change statistics."""
        print(f"\n{Colors.BOLD}Change Statistics:{Colors.RESET}")
        print(f"  Files changed: {stats.total_files}")
        print(f"  Insertions: {Colors.GREEN}+{stats.total_additions}{Colors.RESET}")
        print(f"  Deletions: {Colors.RED}-{stats.total_deletions}{Colors.RESET}")
    
    def generate_json_report(self, info: CommitInfo, stats: ChangeStats) -> str:
        """Generate a JSON report."""
        report = {
            'commit': {
                'type': info.type,
                'scope': info.scope,
                'is_breaking': info.is_breaking,
                'subject': info.subject,
                'body': info.body,
                'footer': info.footer,
            },
            'issues': [
                {
                    'severity': issue.severity.value,
                    'code': issue.code,
                    'message': issue.message,
                    'line': issue.line,
                    'column': issue.column,
                }
                for issue in info.issues
            ],
            'stats': {
                'total_files': stats.total_files,
                'total_additions': stats.total_additions,
                'total_deletions': stats.total_deletions,
                'files': [
                    {
                        'path': fc.path,
                        'type': fc.change_type,
                        'additions': fc.additions,
                        'deletions': fc.deletions,
                    }
                    for fc in stats.file_changes
                ],
            },
        }
        
        return json.dumps(report, indent=2, ensure_ascii=False)


class GitCommitGuard:
    """Main class for GitCommitGuard."""
    
    def __init__(self, config_path: Optional[str] = None, use_colors: bool = True):
        self.config = Config(config_path)
        self.parser = CommitParser(self.config)
        self.analyzer = ChangeAnalyzer(self.config)
        self.reporter = Reporter(use_colors)
    
    def check_commit(self, message: Optional[str] = None, 
                     check_changes: bool = True) -> Tuple[bool, CommitInfo, ChangeStats]:
        """
        Check a commit message and optionally the staged changes.
        
        Returns:
            Tuple of (passed, commit_info, change_stats)
        """
        # Get commit message if not provided
        if message is None:
            message = GitHelper.get_last_commit_message()
        
        if not message:
            self.reporter.print_error("No commit message provided or found")
            return False, CommitInfo(raw_message=""), ChangeStats()
        
        # Parse and validate commit
        info = self.parser.parse(message)
        info.issues = self.parser.validate(info)
        
        # Get change stats
        stats = ChangeStats()
        if check_changes and GitHelper.is_git_repository():
            stats = GitHelper.get_staged_changes()
            staged_files = GitHelper.get_staged_files()
            change_issues = self.analyzer.analyze(stats, staged_files)
            info.issues.extend(change_issues)
        
        return len([i for i in info.issues if i.severity == Severity.ERROR]) == 0, info, stats
    
    def print_report(self, info: CommitInfo, stats: ChangeStats):
        """Print a formatted report."""
        # Print commit info
        self.reporter.print_header("Commit Analysis")
        
        if info.type:
            print(f"{Colors.BOLD}Type:{Colors.RESET} {info.type}")
        if info.scope:
            print(f"{Colors.BOLD}Scope:{Colors.RESET} {info.scope}")
        if info.is_breaking:
            print(f"{Colors.BOLD}Breaking:{Colors.RESET} {Colors.RED}Yes{Colors.RESET}")
        print(f"{Colors.BOLD}Subject:{Colors.RESET} {info.subject}")
        
        if info.body:
            print(f"\n{Colors.BOLD}Body:{Colors.RESET}")
            print(info.body)
        
        if info.footer:
            print(f"\n{Colors.BOLD}Footer:{Colors.RESET}")
            print(info.footer)
        
        # Print change stats
        if stats.total_files > 0:
            self.reporter.print_stats(stats)
        
        # Print issues
        if info.issues:
            self.reporter.print_header("Issues Found")
            for issue in info.issues:
                self.reporter.print_issue(issue)
        
        # Print summary
        errors = len([i for i in info.issues if i.severity == Severity.ERROR])
        warnings = len([i for i in info.issues if i.severity == Severity.WARNING])
        infos = len([i for i in info.issues if i.severity == Severity.INFO])
        
        self.reporter.print_summary(errors, warnings, infos)
    
    def install_hook(self, hook_type: str = 'commit-msg') -> bool:
        """Install a Git hook."""
        if not GitHelper.is_git_repository():
            self.reporter.print_error("Not a git repository")
            return False
        
        hook_path = Path('.git/hooks') / hook_type
        
        if hook_path.exists():
            self.reporter.print_warning(f"{hook_type} hook already exists. Backing up...")
            backup_path = hook_path.with_suffix('.backup')
            hook_path.rename(backup_path)
        
        # Create hook script
        hook_script = f'''#!/bin/sh
# GitCommitGuard {hook_type} hook
# Installed by GitCommitGuard v{__version__}

# Get the commit message file
COMMIT_MSG_FILE="$1"

# Run GitCommitGuard
gitcommitguard check --message-file "$COMMIT_MSG_FILE"

# Exit with the same code as GitCommitGuard
exit $?
'''
        
        hook_path.write_text(hook_script)
        hook_path.chmod(0o755)
        
        self.reporter.print_success(f"{hook_type} hook installed successfully")
        return True
    
    def uninstall_hook(self, hook_type: str = 'commit-msg') -> bool:
        """Uninstall a Git hook."""
        if not GitHelper.is_git_repository():
            self.reporter.print_error("Not a git repository")
            return False
        
        hook_path = Path('.git/hooks') / hook_type
        
        if not hook_path.exists():
            self.reporter.print_warning(f"{hook_type} hook not found")
            return False
        
        hook_path.unlink()
        
        # Restore backup if exists
        backup_path = hook_path.with_suffix('.backup')
        if backup_path.exists():
            backup_path.rename(hook_path)
            self.reporter.print_success(f"Restored backup {hook_type} hook")
        else:
            self.reporter.print_success(f"{hook_type} hook uninstalled")
        
        return True


def create_argument_parser() -> argparse.ArgumentParser:
    """Create the argument parser."""
    parser = argparse.ArgumentParser(
        prog='gitcommitguard',
        description='GitCommitGuard - Intelligent Git Commit Quality Guardian',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  gitcommitguard check                    Check the last commit
  gitcommitguard check -m "feat: add..."  Check a specific message
  gitcommitguard check --staged          Check staged changes
  gitcommitguard install-hook            Install commit-msg hook
  gitcommitguard init                    Create default config

For more information, visit: https://github.com/gitstq/GitCommitGuard
'''
    )
    
    parser.add_argument(
        '--version',
        action='version',
        version=f'%(prog)s {__version__}'
    )
    
    parser.add_argument(
        '--config',
        '-c',
        help='Path to configuration file'
    )
    
    parser.add_argument(
        '--no-color',
        action='store_true',
        help='Disable colored output'
    )
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Check command
    check_parser = subparsers.add_parser(
        'check',
        help='Check commit message and changes'
    )
    check_parser.add_argument(
        '-m', '--message',
        help='Commit message to check'
    )
    check_parser.add_argument(
        '--message-file',
        help='File containing commit message'
    )
    check_parser.add_argument(
        '--staged',
        action='store_true',
        help='Check staged changes'
    )
    check_parser.add_argument(
        '--json',
        action='store_true',
        help='Output in JSON format'
    )
    check_parser.add_argument(
        '--strict',
        action='store_true',
        help='Enable strict mode'
    )
    
    # Install-hook command
    install_parser = subparsers.add_parser(
        'install-hook',
        help='Install Git hooks'
    )
    install_parser.add_argument(
        '--type',
        choices=['commit-msg', 'pre-commit'],
        default='commit-msg',
        help='Type of hook to install'
    )
    
    # Uninstall-hook command
    uninstall_parser = subparsers.add_parser(
        'uninstall-hook',
        help='Uninstall Git hooks'
    )
    uninstall_parser.add_argument(
        '--type',
        choices=['commit-msg', 'pre-commit'],
        default='commit-msg',
        help='Type of hook to uninstall'
    )
    
    # Init command
    init_parser = subparsers.add_parser(
        'init',
        help='Create default configuration file'
    )
    init_parser.add_argument(
        '--force',
        action='store_true',
        help='Overwrite existing configuration'
    )
    
    return parser


def main():
    """Main entry point."""
    parser = create_argument_parser()
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(0)
    
    use_colors = not args.no_color and sys.stdout.isatty()
    
    if args.command == 'init':
        config_path = Path('.gitcommitguardrc')
        if config_path.exists() and not args.force:
            print(f"Configuration file already exists. Use --force to overwrite.")
            sys.exit(1)
        
        config_content = '''[general]
strict_mode = false
max_subject_length = 72
max_body_line_length = 100
require_scope = false
require_body = false
require_footer = false
check_signed_off = false

[types]
allowed_types = feat,fix,docs,style,refactor,perf,test,chore,ci,build,revert

[scopes]
allowed_scopes = 
require_specific_scope = false

[rules]
subject_min_length = 10
subject_max_length = 72
body_min_length = 0
check_trailing_period = true
check_capitalized_subject = false
check_imperative_mood = false

[quality]
max_files_per_commit = 50
max_changes_per_commit = 1000
warn_large_commits = true
check_merge_conflicts = true
check_debug_statements = true
'''
        config_path.write_text(config_content)
        print(f"Created configuration file: {config_path}")
        sys.exit(0)
    
    guard = GitCommitGuard(config_path=args.config, use_colors=use_colors)
    
    if args.command == 'check':
        message = args.message
        
        if args.message_file:
            message = Path(args.message_file).read_text(encoding='utf-8')
        
        if args.strict:
            guard.config.config.set('general', 'strict_mode', 'true')
        
        passed, info, stats = guard.check_commit(
            message=message,
            check_changes=args.staged
        )
        
        if args.json:
            print(guard.reporter.generate_json_report(info, stats))
        else:
            guard.print_report(info, stats)
        
        sys.exit(0 if passed else 1)
    
    elif args.command == 'install-hook':
        success = guard.install_hook(args.type)
        sys.exit(0 if success else 1)
    
    elif args.command == 'uninstall-hook':
        success = guard.uninstall_hook(args.type)
        sys.exit(0 if success else 1)
    
    else:
        parser.print_help()
        sys.exit(0)


if __name__ == '__main__':
    main()
