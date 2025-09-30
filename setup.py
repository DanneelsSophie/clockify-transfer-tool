"""
Setup file for the Clockify Transfer Tool package
"""

from setuptools import setup, find_packages
import os

# Create version.py if it doesn't exist
version_py = """# Version information for Clockify Transfer Tool
__version__ = '0.1.0'
__author__ = 'Sophie Danneels'
__email__ = 'your.email@example.com'
__url__ = 'https://github.com/yourusername/clockify-transfer-tool'
__license__ = 'MIT'
"""

if not os.path.exists('version.py'):
    with open('version.py', 'w') as f:
        f.write(version_py)

# Import version from version.py
exec(open('version.py').read())

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

with open("requirements.txt", "r", encoding="utf-8") as fh:
    requirements = fh.read().splitlines()

setup(
    name="clockify-transfer-tool",
    version=__version__,
    author=__author__,
    author_email=__email__,
    description="A tool for transferring time entries between Clockify workspaces",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url=__url__,
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Developers",
        "Intended Audience :: End Users/Desktop",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.6",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Topic :: Office/Business :: Scheduling",
        "Topic :: Utilities",
    ],
    python_requires=">=3.6",
    install_requires=requirements,
    entry_points={
        "console_scripts": [
            "clockify-transfer=transfer_time_entries:main",
        ],
    },
    extras_require={
        'dev': [
            'pytest>=7.0.0',
            'pytest-cov>=4.0.0',
            'flake8>=6.0.0',
            'black>=23.1.0',
            'isort>=5.12.0',
            'mypy>=1.0.0',
            'tox>=4.0.0',
            'build>=0.10.0',
            'twine>=4.0.0',
            'pre-commit>=3.0.0',
        ]
    },
    include_package_data=True,
    keywords="clockify, time tracking, productivity, transfer, migration",
    project_urls={
        "Bug Reports": "https://github.com/yourusername/clockify-transfer-tool/issues",
        "Source": "https://github.com/yourusername/clockify-transfer-tool",
        "Documentation": "https://github.com/yourusername/clockify-transfer-tool/tree/main/docs",
    },
)
