# Clockify Transfer Tool

[![Python Tests](https://github.com/yourusername/clockify-transfer-tool/actions/workflows/python-tests.yml/badge.svg)](https://github.com/yourusername/clockify-transfer-tool/actions/workflows/python-tests.yml)
[![PyPI version](https://badge.fury.io/py/clockify-transfer-tool.svg)](https://badge.fury.io/py/clockify-transfer-tool)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A simple yet powerful tool for transferring time entries between different Clockify workspaces.

## Features

- Easy transfer of time entries between Clockify workspaces
- Preview time entries before transfer for verification
- Smart filtering to show only items actually used in time entries (projects, tasks, tags)
- Interactive mapping of projects, tasks, and tags between workspaces
- Support for transfers between different Clockify accounts
- Command-line interface with intuitive options

## Installation

### From PyPI (Recommended)

```bash
# Install with pip
pip install clockify-transfer-tool

# Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: .\venv\Scripts\activate
pip install clockify-transfer-tool
```

### From Source

```bash
# Clone the repository
git clone https://github.com/yourusername/clockify-transfer-tool.git
cd clockify-transfer-tool

# Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate  # On Windows: .\venv\Scripts\activate

# Install in development mode
pip install -e .
```

## Quick Start

```bash
# Using the installed package
clockify-transfer --api-key "YOUR_API_KEY" --start-date "2023-01-01" --end-date "2023-01-31"

# Or if running from source
python transfer_time_entries.py --api-key "YOUR_API_KEY" --start-date "2023-01-01" --end-date "2023-01-31"
```

## Usage

```
usage: clockify-transfer [-h] --api-key API_KEY [--separate-key SEPARATE_KEY] --start-date START_DATE 
                        [--end-date END_DATE] [--user-id USER_ID] [--show-entries]
                        [--map-projects] [--map-tasks] [--map-tags]

Transfer time entries between Clockify workspaces.
```

### Available Options

- `--api-key`: Main Clockify API key (required)
- `--start-date`: Start date in YYYY-MM-DD format (required)
- `--end-date`: End date in YYYY-MM-DD format (optional, defaults to today)
- `--separate-key`: Separate API key for target workspace (optional)
- `--user-id`: ID of a specific user whose entries should be transferred (optional)
- `--show-entries`: Display entries before transfer for verification
- `--map-projects`: Enable manual project mapping
- `--map-tags`: Enable manual tag mapping
- `--map-tasks`: Enable manual task mapping

## Example Usage

### Basic Transfer

```bash
clockify-transfer --api-key "YOUR_API_KEY" --start-date "2023-01-01" --end-date "2023-01-31"
```

### Transfer Between Different Clockify Accounts

```bash
clockify-transfer --api-key "SOURCE_API_KEY" --separate-key "TARGET_API_KEY" --start-date "2023-01-01" --end-date "2023-01-31"
```

### Transfer with Project and Tag Mapping

```bash
clockify-transfer --api-key "YOUR_API_KEY" --start-date "2023-01-01" --end-date "2023-01-31" --map-projects --map-tags
```

### Show Entries Before Transfer

```bash
clockify-transfer --api-key "YOUR_API_KEY" --start-date "2023-01-01" --end-date "2023-01-31" --show-entries
```

## Creating a Standalone Executable

You can create a standalone executable with PyInstaller:

```bash
# Install PyInstaller
pip install pyinstaller

# Create the executable
pyinstaller --onefile --name=clockify_transfer transfer_time_entries.py
```

The executable will be created in the `dist/` folder and can be used directly without a Python installation.

## Planned Improvements

- Automatic creation of missing tags in the target workspace
- Support for automatically creating missing projects
- Option to transfer entries one by one with interactive validation
- Option to directly specify a default project_id
- Configuration file support for storing mapping preferences
- Batch mode for automated transfers
- Graphical user interface (GUI) version

## Documentation

For more detailed documentation, visit:

- [API Documentation](https://github.com/yourusername/clockify-transfer-tool/blob/main/docs/api.md)
- [Usage Guide](https://github.com/yourusername/clockify-transfer-tool/blob/main/docs/usage.md)
- [Examples](https://github.com/yourusername/clockify-transfer-tool/tree/main/examples)

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request or open an Issue.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/amazing-feature`)
3. Install development dependencies (`pip install -e ".[dev]"`)
4. Make your changes
5. Run tests (`pytest`)
6. Commit your changes (`git commit -m 'Add some amazing feature'`)
7. Push to the branch (`git push origin feature/amazing-feature`)
8. Open a Pull Request

Please read [CONTRIBUTING.md](CONTRIBUTING.md) for details on our code of conduct and the process for submitting pull requests.
