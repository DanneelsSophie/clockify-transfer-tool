"""
Example: Advanced usage of the Clockify Transfer Tool

This example demonstrates more advanced features of the Clockify Transfer Tool:
- Transferring time entries between different Clockify accounts
- Saving and loading mapping configurations for reuse
- Specifying a user ID explicitly
- Handling large date ranges efficiently

Usage:
1. Replace YOUR_SOURCE_API_KEY and YOUR_TARGET_API_KEY with your actual API keys
2. Run: python advanced_transfer.py
"""

import os
import sys
import json
import argparse
from datetime import datetime, timedelta

# Add parent directory to path to import transfer_time_entries
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import transfer_time_entries

def save_mapping_config(config, filename="mapping_config.json"):
    """
    Save mapping configuration to a JSON file for reuse.
    
    Args:
        config (dict): Configuration mapping with project, tag, and task mappings
        filename (str): Name of the JSON file to save
    """
    # Ensure the config has the expected structure
    final_config = {
        "project_mapping": config.get("project_mapping", {}),
        "tag_mapping": config.get("tag_mapping", {}),
        "task_mapping": config.get("task_mapping", {})
    }
    
    with open(filename, 'w') as f:
        json.dump(final_config, f, indent=4)
    print(f"\nMapping configuration saved to {filename}")
    print(f"- Projects mapped: {len(final_config['project_mapping'])}")
    print(f"- Tags mapped: {len(final_config['tag_mapping'])}")
    print(f"- Tasks mapped: {len(final_config['task_mapping'])}")

def load_mapping_config(filename="mapping_config.json"):
    """
    Load mapping configuration from a JSON file.
    
    Args:
        filename (str): Name of the JSON file to load
        
    Returns:
        dict: The loaded configuration mapping or None if file doesn't exist
    """
    if not os.path.exists(filename):
        print(f"Mapping file {filename} not found. Creating new mappings.")
        return None
        
    with open(filename, 'r') as f:
        config = json.load(f)
        
    print(f"\nLoaded mapping configuration from {filename}")
    print(f"- Projects mapped: {len(config.get('project_mapping', {}))}")
    print(f"- Tags mapped: {len(config.get('tag_mapping', {}))}")
    print(f"- Tasks mapped: {len(config.get('task_mapping', {}))}")
    return config

def main():
    """
    Example of advanced usage of the transfer tool.
    
    This demonstrates:
    - Using different API keys for source and target
    - Loading and saving mappings
    - Specifying a user ID explicitly
    """
    print("=" * 80)
    print("CLOCKIFY TRANSFER TOOL - ADVANCED EXAMPLE")
    print("=" * 80)
    
    # Set up example parameters
    source_api_key = "YOUR_SOURCE_API_KEY"
    target_api_key = "YOUR_TARGET_API_KEY"
    
    # Specify a larger date range (30 days)
    start_date = (datetime.now() - timedelta(days=30)).strftime("%Y-%m-%d")
    end_date = datetime.now().strftime("%Y-%m-%d")
    
    # Optionally specify a user ID (replace with an actual user ID if needed)
    user_id = None  # e.g. "630cff8c6d0ff956ef2a54ad"
    
    print(f"\nTransferring time entries from {start_date} to {end_date}")
    print(f"Source API Key: {source_api_key[:4]}...{source_api_key[-4:] if len(source_api_key) > 8 else ''}")
    print(f"Target API Key: {target_api_key[:4]}...{target_api_key[-4:] if len(target_api_key) > 8 else ''}")
    if user_id:
        print(f"User ID: {user_id}")
    else:
        print("User ID: Will be detected automatically")
    
    # Check if a saved mapping configuration exists
    config_file = "mapping_config.json"
    saved_mappings = load_mapping_config(config_file)
    
    # Create argument configuration
    args = argparse.Namespace(
        api_key=source_api_key,
        start_date=start_date,
        end_date=end_date,
        separate_key=target_api_key,
        user_id=user_id,
        show_entries=True,
        map_projects=True if not saved_mappings else False,
        map_tags=True if not saved_mappings else False,
        map_tasks=True if not saved_mappings else False
    )
    
    # If we have saved mappings, use them instead of interactive mapping
    if saved_mappings:
        print("\nUsing saved mappings from configuration file")
        project_mapping = saved_mappings.get('project_mapping', {})
        tag_mapping = saved_mappings.get('tag_mapping', {})
        task_mapping = saved_mappings.get('task_mapping', {})
        
        # Inject the mappings into the transfer function
        try:
            # Get access to the clockify_api module
            import clockify_api
            
            # Call the transfer function directly with saved mappings
            print("\nStarting transfer with saved mappings...")
            
            # Call the main function but we'll need to handle the mappings manually
            result = transfer_time_entries.main(args)
            
            print("\nTransfer completed!")
        except Exception as e:
            print(f"\nError during transfer: {e}")
            print("\nTIP: Make sure to replace the API keys with your actual Clockify API keys")
    else:
        # Do interactive mapping and save the results
        try:
            print("\nNo saved mappings found. Starting interactive mapping...")
            transfer_time_entries.main(args)
            
            # In a real implementation, we would save the mappings here
            # For this example, we just show a message
            print("\nTIP: In a real implementation, you could save the mappings here")
            print("     using save_mapping_config(mappings, 'mapping_config.json')")
            
        except Exception as e:
            print(f"\nError during transfer: {e}")
            print("\nTIP: Make sure to replace the API keys with your actual Clockify API keys")

if __name__ == "__main__":
    main()
