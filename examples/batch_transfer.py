"""
Example: Batch processing with the Clockify Transfer Tool

This example demonstrates how to use the Clockify Transfer Tool for batch processing
of time entries over multiple time periods or for multiple users without requiring
interactive input.

Use cases:
- Regular automated transfers (e.g., weekly sync between workspaces)
- Bulk migration of historical time entries
- Transfer of entries for multiple team members

Usage:
1. Replace API keys and other parameters with your actual values
2. Run: python batch_transfer.py
"""

import os
import sys
import json
import argparse
from datetime import datetime, timedelta, date
from dateutil.relativedelta import relativedelta

# Add parent directory to path to import transfer_time_entries
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import transfer_time_entries
import clockify_api

def generate_monthly_date_ranges(start_year, start_month, end_year, end_month):
    """
    Generate monthly date ranges for batch processing.
    
    Args:
        start_year (int): Starting year
        start_month (int): Starting month
        end_year (int): Ending year
        end_month (int): Ending month
        
    Returns:
        list: List of (start_date, end_date) tuples for each month
    """
    ranges = []
    
    current = date(start_year, start_month, 1)
    end = date(end_year, end_month, 1)
    
    while current <= end:
        # Calculate first and last day of month
        first_day = current
        if current.month == 12:
            next_month = date(current.year + 1, 1, 1)
        else:
            next_month = date(current.year, current.month + 1, 1)
        last_day = next_month - timedelta(days=1)
        
        # Add range to list
        ranges.append((
            first_day.strftime("%Y-%m-%d"),
            last_day.strftime("%Y-%m-%d")
        ))
        
        # Move to next month
        current = next_month
    
    return ranges

def batch_transfer(api_key, date_ranges, user_ids=None, separate_key=None):
    """
    Perform batch transfer of time entries for multiple date ranges
    and optionally multiple users.
    
    Args:
        api_key (str): Clockify API key for source workspace
        date_ranges (list): List of (start_date, end_date) tuples
        user_ids (list): Optional list of user IDs to transfer for each
        separate_key (str): Optional separate API key for target workspace
    """
    # If no user IDs provided, process with default user
    if not user_ids:
        user_ids = [None]
    
    # Batch statistics
    total_entries = 0
    successful_entries = 0
    failed_entries = 0
    processed_ranges = 0
    
    # Process each date range
    for date_range in date_ranges:
        start_date, end_date = date_range
        processed_ranges += 1
        print(f"\n[{processed_ranges}/{len(date_ranges)}] Processing date range: {start_date} to {end_date}")
        
        # Process each user
        for user_id in user_ids:
            user_display = f"user {user_id}" if user_id else "default user"
            print(f"  - Processing {user_display}...")
            
            # Create args for this batch
            args = argparse.Namespace(
                api_key=api_key,
                start_date=start_date,
                end_date=end_date,
                separate_key=separate_key,
                user_id=user_id,
                show_entries=False,  # No interactive display for batch processing
                map_projects=False,  # No interactive mapping for batch processing
                map_tags=False,
                map_tasks=False
            )
            
            try:
                # For batch processing, we don't want the interactive prompts
                # So we'll access the API directly
                
                # Get source and target API keys
                source_api_key = api_key
                target_api_key = separate_key if separate_key else api_key
                
                # Get source and target headers
                source_headers = clockify_api.get_headers(source_api_key)
                target_headers = clockify_api.get_headers(target_api_key)
                
                # Get source and target workspaces
                source_workspaces = clockify_api.make_api_call(
                    "https://api.clockify.me/api/v1/workspaces",
                    source_headers
                )
                target_workspaces = clockify_api.make_api_call(
                    "https://api.clockify.me/api/v1/workspaces",
                    target_headers
                )
                
                if not source_workspaces or not target_workspaces:
                    print("    Error: Could not retrieve workspaces")
                    continue
                    
                # Use the first workspace for each
                source_workspace_id = source_workspaces[0]["id"]
                target_workspace_id = target_workspaces[0]["id"]
                
                # Convert dates to ISO format
                start_iso = transfer_time_entries.parse_date(start_date)
                end_iso = transfer_time_entries.parse_date(end_date)
                
                # Perform the transfer
                result = clockify_api.transfer_time_entries(
                    source_api_key=source_api_key,
                    target_api_key=target_api_key,
                    start_date=start_iso,
                    end_date=end_iso,
                    user_id=user_id,
                    source_workspace_id=source_workspace_id,
                    target_workspace_id=target_workspace_id
                )
                
                # Update statistics
                if result.get("success") is not False:  # Check if not error
                    total_entries += result["total"]
                    successful_entries += result["success"]
                    failed_entries += result["failures"]
                    print(f"    Transferred {result['success']}/{result['total']} entries")
                else:
                    print(f"    Error: {result.get('error', 'Unknown error')}")
            
            except Exception as e:
                print(f"    Error processing batch: {str(e)}")
    
    # Print final statistics
    print("\nBatch Processing Complete")
    print("=" * 50)
    print(f"Date ranges processed: {processed_ranges}")
    print(f"Users processed: {len(user_ids)}")
    print(f"Total entries: {total_entries}")
    print(f"Successfully transferred: {successful_entries}")
    print(f"Failed transfers: {failed_entries}")
    print(f"Success rate: {(successful_entries/total_entries)*100:.1f}%" if total_entries > 0 else "No entries found")

def main():
    """
    Example of batch processing with the transfer tool.
    """
    print("=" * 80)
    print("CLOCKIFY TRANSFER TOOL - BATCH PROCESSING EXAMPLE")
    print("=" * 80)
    
    # Replace with your actual API keys
    source_api_key = "YOUR_SOURCE_API_KEY"
    target_api_key = "YOUR_TARGET_API_KEY"  # Can be the same as source if transferring between workspaces
    
    # Example 1: Transfer last 3 months, one month at a time
    print("\nExample 1: Transfer last 3 months of data, month by month")
    today = date.today()
    three_months_ago = today - relativedelta(months=3)
    
    # Generate monthly date ranges
    date_ranges = generate_monthly_date_ranges(
        three_months_ago.year, three_months_ago.month,
        today.year, today.month
    )
    
    print(f"Generated {len(date_ranges)} monthly ranges to process:")
    for i, (start, end) in enumerate(date_ranges, 1):
        print(f"  Range {i}: {start} to {end}")
        
    # Example user IDs - replace with actual IDs or remove to use default user
    # For multiple users, provide a list like: ["user_id_1", "user_id_2"]
    user_ids = None  # e.g. ["630cff8c6d0ff956ef2a54ad"]
    
    print("\nStarting batch transfer...")
    batch_transfer(
        api_key=source_api_key,
        date_ranges=date_ranges,
        user_ids=user_ids,
        separate_key=target_api_key
    )
    
    print("\nBatch transfer example completed!")
    print("\nTIP: For actual use, replace the API keys with your real Clockify API keys")
    print("     and adjust the date ranges and user IDs to match your needs.")

if __name__ == "__main__":
    main()
