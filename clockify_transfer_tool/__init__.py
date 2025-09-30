"""
Clockify Transfer Tool
=====================

A tool for transferring time entries between different Clockify workspaces.

This package provides functionality to:
- Connect to the Clockify API
- Retrieve time entries from source workspace
- Create corresponding time entries in target workspace
- Map projects, tasks, and tags between workspaces
"""

# Import version info
from version import __version__, __author__, __email__, __url__, __license__

# Re-export core functionality
from clockify_api import ClockifyAPI
from transfer_time_entries import transfer_time_entries, main

__all__ = ['ClockifyAPI', 'transfer_time_entries', 'main',
           '__version__', '__author__', '__email__', '__url__', '__license__']
