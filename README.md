# DEBUGSYS

DEBUGSYS is a custom implementation of a debugging system designed to provide developers with an efficient way to manage and log messages during the development process. It offers a modular logging system, allowing for easy integration and management of multiple loggers.

## Table of Contents

- [DEBUGSYS](#debugsys)
  - [Table of Contents](#table-of-contents)
  - [Getting Started](#getting-started)
    - [Prerequisites](#prerequisites)
    - [Installation](#installation)
    - [Usage](#usage)
    - [Additional Usage Examples](#additional-usage-examples)
    - [Logger Names](#logger-names)
    - [Using DebugSys](#using-debugsys)
    - [Running the Tests](#running-the-tests)
    - [Releasing a Version](#releasing-a-version)
  - [Features](#features)
  - [Contributing](#contributing)
  - [License](#license)
  - [Contact](#contact)

## Getting Started

This project provides a comprehensive logging system that allows developers to track and manage logs efficiently. It supports multiple loggers, each configurable with its own output file.

### Prerequisites

Before you begin, ensure you have the following software installed:

```bash
Python 3.10 or above
```

### Installation
Install the latest release from [PyPI](https://pypi.org/project/debug-sys/):

```bash
pip install debug-sys
```

The package is imported as `debug_sys`.

To install from source instead:

```bash
# Clone the repository
git clone https://github.com/Flyns157/debug_sys.git

# Navigate to the project directory
cd debug_sys

# Install the package and its dependencies
pip install .
```

### Usage
To use DEBUGSYS, you can create instances of LogManager and manage your loggers effectively. Here's a basic example:

```python
from debug_sys.log_manager import LogManager


# Initialize the log manager
log_manager = LogManager()

# Add a new logger
log_manager.add_logger('example_logger', 'example.log')

# Log a message
log_manager.log('example_logger', 'INFO', 'This is an informational message.')

# Print the last 5 log messages
log_manager.print_logs('example_logger', limit=5)
```

### Additional Usage Examples
Clear Logs: You can clear the logs of a specific logger.

```python
import os

os.makedirs('archive', exist_ok=True)
log_manager.clear_logs('example_logger', archive=True, saving_folder='archive/')
```

The archive is named after the date of the first entry, for example `2026-12-23_141705.log`. If that name is taken, `_1`, `_2`, etc. is added, so an existing archive is never overwritten. An empty log creates no archive.

The `saving_folder` must already exist. If it does not, the archive is saved next to the log file and a `UserWarning` names both folders.

Entry numbers continue from the highest number already in the file when an existing log is reopened. A single `Logger` can be shared between threads. Several `Logger` objects or processes writing to the same file are not coordinated.

Accessing Loggers: You can access loggers directly via their names, as an attribute or with square brackets.

```python
log_manager.example_logger.log('ERROR', 'An error occurred.')
log_manager['example_logger'].log('ERROR', 'Another error occurred.')
```

### Logger Names
Names are case-sensitive. A logger's name depends on how it is added:

| How the logger is added | Name |
| --- | --- |
| `add_logger('api', 'logs/server.log')` | `api`: the given name, unchanged |
| `LogManager(api=Logger('logs/server.log'))` | `api`: the keyword, unchanged |
| `LogManager(Logger('logs/server.log'))` | `SERVER`: the file name without its folder or `.log`, in uppercase |

```python
from debug_sys import Logger

named_manager = LogManager(Logger('logs/server.log'), worker=Logger('logs/jobs.log'))

named_manager.SERVER.log('INFO', 'Named after its file.')
named_manager.worker.log('INFO', 'Named by its keyword.')
```

If two loggers passed to `LogManager(...)` have the same name, it raises `ValueError`: pass one of them by keyword to rename it. Calling `add_logger()` with an existing name also raises `ValueError`: the existing logger stays in place and no file is created. To replace a logger on purpose, remove it first; its log file is kept:

```python
del log_manager.loggers['example_logger']
log_manager.add_logger('example_logger', 'other.log')
```

A name that is already an attribute of `LogManager`, such as `log`, triggers a `UserWarning`. That logger is only reachable with square brackets: `log_manager['log']`.

### Using DebugSys
`DebugSys` writes to a single file, with a minimum level and a custom format:

```python
from debug_sys import Config, DebugSys, Levels

debug = DebugSys(Config(
    log_dir='logs',
    log_file='app.log',
    log_level=Levels.WARNING,
    log_format='{date} [{type}] #{number} {message}',
    log_date_format='%d/%m/%Y %H:%M',
))

debug.info('Ignored: below WARNING.')
debug.critical('Database unreachable.')  # 23/12/2026 17:30 [CRITICAL] #1 Database unreachable.
debug.logger.print_logs()
```

Only `log_dir` and `log_file` are required. By default, every level is written, in the same format as `Logger`.

`log_date_format` uses the `strftime` syntax. `log_format` is a `str.format` template with these fields:

| Field | Content |
| --- | --- |
| `{number}` | Entry number (integer, so `{number:05d}` works) |
| `{date}` | Date and time, formatted with `log_date_format` |
| `{type}` | Message type, such as `INFO` |
| `{message}` | Message text, limited to 150 characters |

An unknown field raises `ValueError` when `DebugSys` is created. `log_level` can be changed later through `debug.config.log_level`; the other settings are read once, at creation.

When an existing file is reopened, numbering continues if `{number}` is written in decimal, optionally padded with zeros or spaces. With a custom format, archives made by `debug.logger.clear_logs()` are named after the current time instead of the first entry.

### Running the Tests
From the project root, run the whole test suite with:

```bash
python -m unittest discover -v
```

Tests live in the `tests` folder, with one `test_<topic>.py` file per topic. GitHub Actions runs them on every pull request and on every push to `dev`.

### Releasing a Version
1. On `dev`, set `__version__` in `debug_sys/__init__.py` and move the "Non publié" lines of CHANGELOG.md under a `## X.Y.Z - YYYY-MM-DD` heading.
2. Open a pull request from `dev` to `main` and merge it.

GitHub Actions then runs the tests, puts the `vX.Y.Z` tag on the merged commit and creates a GitHub release with the changelog notes, the wheel and the source archive. If that version already has a tag, nothing is released.

The same packages are then uploaded to PyPI, once a reviewer approves the `pypi` deployment on the workflow run page. This needs two settings, made once:

- On GitHub, a `pypi` environment with at least one required reviewer. Without it, nothing is uploaded.
- On PyPI, a trusted publisher for the project: owner `Flyns157`, repository `debug_sys`, workflow `release.yml`, environment `pypi`.

## Features
Multiple Loggers: Manage multiple loggers with different configurations.
Log Management: Add, clear, and print logs easily.
Customizable Logging: Set file names and content size limits for logs.

Archiving: Option to archive logs before clearing them.

## Contributing
We welcome contributions to DEBUGSYS! If you would like to contribute, please follow these steps:

Fork the repository
Create your feature branch (git checkout -b feature/NewFeature)
If the behavior changes, add a line to the "Non publié" (unreleased) section of CHANGELOG.md
Commit your changes (git commit -m 'Add some NewFeature')
Push to the branch (git push origin feature/NewFeature)
Open a pull request
Please ensure your code adheres to the project's coding standards and includes appropriate tests.

## License
This project is licensed under the MIT License. See the LICENSE file for more details.

## Contact
CUISSET Mattéo - [matteo.cuisset@gmail.com](mailto:matteo.cuisset@gmail.com)

Project Link: [GitHub Repository Link](https://github.com/Flyns157/debug_sys.git)
