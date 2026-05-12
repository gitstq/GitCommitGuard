#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GitCommitGuard - Setup script
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
readme_path = Path(__file__).parent / "README.md"
long_description = readme_path.read_text(encoding='utf-8') if readme_path.exists() else ""

setup(
    name='gitcommitguard',
    version='1.0.0',
    description='Intelligent Git Commit Quality Guardian - 智能Git提交规范检查与代码质量门禁工具',
    long_description=long_description,
    long_description_content_type='text/markdown',
    author='GitCommitGuard Team',
    author_email='gitcommitguard@example.com',
    url='https://github.com/gitstq/GitCommitGuard',
    py_modules=['gitcommitguard'],
    python_requires='>=3.8',
    entry_points={
        'console_scripts': [
            'gitcommitguard=gitcommitguard:main',
            'gcg=gitcommitguard:main',
        ],
    },
    classifiers=[
        'Development Status :: 5 - Production/Stable',
        'Environment :: Console',
        'Intended Audience :: Developers',
        'License :: OSI Approved :: MIT License',
        'Operating System :: OS Independent',
        'Programming Language :: Python :: 3',
        'Programming Language :: Python :: 3.8',
        'Programming Language :: Python :: 3.9',
        'Programming Language :: Python :: 3.10',
        'Programming Language :: Python :: 3.11',
        'Programming Language :: Python :: 3.12',
        'Topic :: Software Development :: Quality Assurance',
        'Topic :: Software Development :: Version Control :: Git',
        'Topic :: Utilities',
    ],
    keywords='git commit conventional-commits lint quality assurance cli',
    project_urls={
        'Bug Reports': 'https://github.com/gitstq/GitCommitGuard/issues',
        'Source': 'https://github.com/gitstq/GitCommitGuard',
    },
)
