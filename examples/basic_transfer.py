"""
Example: Basic usage of the Clockify Transfer Tool

This example shows how to transfer time entries from one workspace to another
for a specific date range. It demonstrates:
- Setting up the transfer with minimal configuration
- Displaying entries before transferring
- Interactive project and tag mapping

Usage:
1. Replace YOUR_API_KEY_HERE with your actual Clockify API key
2. Run: python basic_transfer.py
"""

import os
import sys
import argparse
from datetime import datetime, timedelta

# Add parent directory to path to import transfer_time_entries
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import transfer_time_entries

def main():
    """
    Example of basic usage of the transfer tool.
    
    This function demonstrates how to set up and execute a basic time entry transfer
    with minimal configuration, showing entries before transferring and using
    interactive mapping for projects and tags.
    """
    print("=" * 80)
    print("CLOCKIFY TRANSFER TOOL - BASIC EXAMPLE")
    print("=" * 80)
    
    # Set up example parameters
    # Replace this with your actual Clockify API key
    api_key = "YOUR_API_KEY_HERE"
    
    # This example transfers time entries from the past week
    # You can modify these dates as needed
    start_date = (datetime.now() - timedelta(days=7)).strftime("%Y-%m-%d")
    end_date = datetime.now().strftime("%Y-%m-%d")
    
    print(f"\nTransferring time entries from {start_date} to {end_date}")
    print("API Key: " + api_key[:4] + "..." + api_key[-4:] if len(api_key) > 8 else "Invalid key")
    print("\nFeatures used in this example:")
    print("- Interactive workspace selection")
    print("- Display time entries before transfer")
    print("- Interactive project mapping")
    print("- Interactive tag mapping")
    print("- Interactive task mapping")
    
    # Create arguments similar to command line usage
    args = argparse.Namespace(
        api_key=api_key,
        start_date=start_date,
        end_date=end_date,
        separate_key=None,  # Using same API key for source and target
        user_id=None,       # Will try to detect user automatically
        show_entries=True,  # Show entries before transferring
        map_projects=True,  # Enable interactive project mapping
        map_tags=True,      # Enable interactive tag mapping
        map_tasks=True      # Enable interactive task mapping
    )
    
    # Call the main function from transfer_time_entries
    try:
        transfer_time_entries.main(args)
        print("\nTransfer example completed!")
    except Exception as e:
        print(f"\nError during transfer: {e}")
        print("\nTIP: Make sure to replace 'YOUR_API_KEY_HERE' with your actual Clockify API key")
        print("     You can get your API key from https://app.clockify.me/user/settings")

if __name__ == "__main__":
    main()
