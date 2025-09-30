#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import argparse
from datetime import datetime, timedelta
import clockify_api

def parse_date(date_str):
    """Convert a date in 'YYYY-MM-DD' format to ISO 8601 format"""
    try:
        # If the date is already in ISO format, return it directly
        if 'T' in date_str and 'Z' in date_str:
            return date_str
        
        dt = datetime.strptime(date_str, "%Y-%m-%d")
        
        # Note: Disabled future date checking since system time may not match actual working date
        # This allows handling cases where the system thinks dates are in the future
        
        return dt.strftime("%Y-%m-%dT00:00:00Z")
    except ValueError:
        raise ValueError(f"Invalid date format: {date_str}. Use the format 'YYYY-MM-DD'.")

def get_all_workspaces(api_key):
    """Get all workspaces for the user with the given API key"""
    headers = clockify_api.get_headers(api_key)
    url = "https://api.clockify.me/api/v1/workspaces"
    return clockify_api.make_api_call(url, headers) or []

def select_workspace(workspaces, purpose):
    """Let the user select a workspace from the list"""
    if not workspaces:
        print(f"No workspaces found for {purpose}")
        return None
        
    print(f"\nAvailable workspaces for {purpose}:")
    for i, workspace in enumerate(workspaces, 1):
        print(f"{i}. {workspace['name']}")
    
    while True:
        try:
            choice = int(input(f"Select {purpose} workspace (1-{len(workspaces)}): "))
            if 1 <= choice <= len(workspaces):
                return workspaces[choice-1]
            else:
                print(f"Please enter a number between 1 and {len(workspaces)}")
        except ValueError:
            print("Please enter a valid number")

def display_time_entries(workspace_id, user_id, start_date, end_date, headers):
    """Display time entries for the given parameters"""
    print("\nFetching time entries...")
    # First try with the specified user_id
    time_entries = clockify_api.get_time_entries(workspace_id, user_id, start_date, end_date, headers)
    
    if not time_entries:
        print("No time entries found for the specified period and user.")
        
        # If no entries found, suggest trying without user_id
        if user_id:
            print("Would you like to try viewing time entries without specifying a user? (This will use your API key's default user)")
            retry = input("Try again with default user? (y/n): ")
            if retry.lower() == 'y':
                # Try again with "me" as user_id
                print("Trying with the API key's default user...")
                time_entries = clockify_api.get_time_entries(workspace_id, "me", start_date, end_date, headers)
                if not time_entries:
                    print("Still no time entries found. Please check your dates and permissions.")
                    return False
            else:
                return False
        else:
            return False
    
    # Get all projects
    all_projects = clockify_api.get_projects(workspace_id, headers)
    
    # Get only the projects used in these entries
    used_projects = get_used_projects(time_entries, all_projects)
    
    # Get all tags and filter to only show used ones
    all_tags = get_tags(workspace_id, headers)
    used_tags = get_used_tags(time_entries, all_tags)
    
    # Get all tasks for each project
    all_tasks = {}
    for project_id in used_projects.keys():  # Only get tasks for used projects
        project_tasks = get_tasks(workspace_id, project_id, headers)
        if project_tasks:
            all_tasks[project_id] = project_tasks
    
    # Get only the tasks used in these entries
    used_tasks = get_used_tasks(time_entries, all_tasks)
    
    print(f"\n{len(time_entries)} time entries found:")
    
    # Display used projects
    if used_projects:
        print("\nProjects used in these entries:")
        for project_id, project_name in used_projects.items():
            print(f"- {project_name} (ID: {project_id})")
    
    # Display used tags
    if used_tags:
        print("\nTags used in these entries:")
        for tag_id, tag_name in used_tags.items():
            print(f"- {tag_name} (ID: {tag_id})")
    
    # Display used tasks
    if used_tasks:
        print("\nTasks used in these entries:")
        for task_id, task_name in used_tasks.items():
            print(f"- {task_name} (ID: {task_id})")
    
    print("-" * 100)
    print(f"{'Date':<12} {'Start':<10} {'End':<10} {'Duration':<10} {'Project':<15} {'Task':<15} {'Tags':<15} {'Description'}")
    print("-" * 100)
    
    for entry in time_entries:
        # Extract date and time
        start_time = entry["timeInterval"]["start"]
        start_dt = datetime.strptime(start_time, "%Y-%m-%dT%H:%M:%SZ")
        date_str = start_dt.strftime("%Y-%m-%d")
        start_str = start_dt.strftime("%H:%M:%S")
        
        # Handle end time (might be missing for running entries)
        end_str = "Running"
        duration = "Running"
        if "end" in entry["timeInterval"]:
            end_time = entry["timeInterval"]["end"]
            end_dt = datetime.strptime(end_time, "%Y-%m-%dT%H:%M:%SZ")
            end_str = end_dt.strftime("%H:%M:%S")
            
            # Calculate duration
            duration_seconds = (end_dt - start_dt).total_seconds()
            hours, remainder = divmod(duration_seconds, 3600)
            minutes, seconds = divmod(remainder, 60)
            duration = f"{int(hours):02}:{int(minutes):02}:{int(seconds):02}"
        
        # Get project name if available
        project_name = "No project"
        if "projectId" in entry:
            project_name = all_projects.get(entry["projectId"], "Unknown project")
        
        # Get task name if available
        task_name = ""
        if "taskId" in entry and "projectId" in entry:
            project_tasks = all_tasks.get(entry["projectId"], {})
            task_name = project_tasks.get(entry["taskId"], "")
        
        # Get tag names if available
        tag_str = ""
        if "tagIds" in entry and entry["tagIds"]:
            tag_names = []
            for tag_id in entry["tagIds"]:
                tag_name = all_tags.get(tag_id, "")
                if tag_name:
                    tag_names.append(tag_name)
            tag_str = ", ".join(tag_names)
        
        # Get description
        description = entry.get("description", "No description")
        
        # Print entry details
        print(f"{date_str:<12} {start_str:<10} {end_str:<10} {duration:<10} {project_name[:15]:<15} {task_name[:15]:<15} {tag_str[:15]:<15} {description[:30]}")
    
    return True

def get_tags(workspace_id, headers):
    """Get all tags from a workspace"""
    url = f"https://api.clockify.me/api/v1/workspaces/{workspace_id}/tags"
    tags = clockify_api.make_api_call(url, headers) or []
    return {tag["id"]: tag["name"] for tag in tags}

def create_project_mapping(source_projects, target_projects, used_projects=None):
    """Create a mapping between source and target projects"""
    project_mapping = {}
    
    # If we have used_projects, filter to only show those
    if used_projects:
        source_projects = {project_id: project_name for project_id, project_name in source_projects.items() 
                         if project_id in used_projects}
    
    print("\nProject mapping:")
    print("-" * 60)
    print("The following projects need to be mapped from source to target:")
    
    for source_id, source_name in source_projects.items():
        print(f"\nSource project: {source_name}")
        
        # Try to find exact match first
        exact_match = None
        for target_id, target_name in target_projects.items():
            if target_name.lower() == source_name.lower():
                exact_match = target_id
                break
        
        if exact_match:
            print(f"Found exact match: {target_projects[exact_match]}")
            project_mapping[source_id] = exact_match
            continue
        
        # No exact match, show options
        print("Select target project to map to:")
        print("0. No mapping (skip this project)")
        for i, (target_id, target_name) in enumerate(target_projects.items(), 1):
            print(f"{i}. {target_name}")
        
        while True:
            try:
                choice = int(input("Enter your choice (0-{0}): ".format(len(target_projects))))
                if choice == 0:
                    print(f"Skipping project: {source_name}")
                    break
                elif 1 <= choice <= len(target_projects):
                    target_id = list(target_projects.keys())[choice-1]
                    project_mapping[source_id] = target_id
                    print(f"Mapped '{source_name}' to '{target_projects[target_id]}'")
                    break
                else:
                    print(f"Please enter a number between 0 and {len(target_projects)}")
            except ValueError:
                print("Please enter a valid number")
    
    return project_mapping

def create_tag_mapping(source_tags, target_tags, used_tags=None):
    """Create a mapping between source and target tags"""
    tag_mapping = {}
    
    # If we have used_tags, filter to only show those
    if used_tags:
        source_tags = {tag_id: tag_name for tag_id, tag_name in source_tags.items() 
                      if tag_id in used_tags}
    
    print("\nTag mapping:")
    print("-" * 60)
    print("The following tags need to be mapped from source to target:")
    
    for source_id, source_name in source_tags.items():
        print(f"\nSource tag: {source_name}")
        
        # Try to find exact match first
        exact_match = None
        for target_id, target_name in target_tags.items():
            if target_name.lower() == source_name.lower():
                exact_match = target_id
                break
        
        if exact_match:
            print(f"Found exact match: {target_tags[exact_match]}")
            tag_mapping[source_id] = exact_match
            continue
        
        # No exact match, show options
        print("Select target tag to map to:")
        print("0. No mapping (skip this tag)")
        for i, (target_id, target_name) in enumerate(target_tags.items(), 1):
            print(f"{i}. {target_name}")
        
        while True:
            try:
                choice = int(input("Enter your choice (0-{0}): ".format(len(target_tags))))
                if choice == 0:
                    print(f"Skipping tag: {source_name}")
                    break
                elif 1 <= choice <= len(target_tags):
                    target_id = list(target_tags.keys())[choice-1]
                    tag_mapping[source_id] = target_id
                    print(f"Mapped '{source_name}' to '{target_tags[target_id]}'")
                    break
                else:
                    print(f"Please enter a number between 0 and {len(target_tags)}")
            except ValueError:
                print("Please enter a valid number")
    
    return tag_mapping

def get_tasks(workspace_id, project_id, headers):
    """Get all tasks from a specific project in a workspace"""
    url = f"https://api.clockify.me/api/v1/workspaces/{workspace_id}/projects/{project_id}/tasks"
    tasks = clockify_api.make_api_call(url, headers) or []
    return {task["id"]: task["name"] for task in tasks}

def get_used_tags(entries, all_tags):
    """Get only the tags used in the provided time entries"""
    used_tag_ids = set()
    
    # Collect all tag IDs used in entries
    for entry in entries:
        if "tagIds" in entry and entry["tagIds"]:
            for tag_id in entry["tagIds"]:
                used_tag_ids.add(tag_id)
    
    # Create a dictionary with only the used tags
    used_tags = {tag_id: all_tags.get(tag_id, "Unknown Tag") 
                for tag_id in used_tag_ids if tag_id in all_tags}
    
    return used_tags

def get_used_tasks(entries, all_projects_tasks):
    """Get only the tasks used in the provided time entries"""
    used_task_ids = set()
    
    # Collect all task IDs used in entries
    for entry in entries:
        if "taskId" in entry and entry["taskId"]:
            used_task_ids.add(entry["taskId"])
    
    # Create a dictionary with only the used tasks
    used_tasks = {}
    for project_id, tasks in all_projects_tasks.items():
        for task_id, task_name in tasks.items():
            if task_id in used_task_ids:
                used_tasks[task_id] = task_name
    
    return used_tasks

def get_used_projects(entries, all_projects):
    """Get only the projects used in the provided time entries"""
    used_project_ids = set()
    
    # Collect all project IDs used in entries
    for entry in entries:
        if "projectId" in entry:
            used_project_ids.add(entry["projectId"])
    
    # Create a dictionary with only the used projects
    used_projects = {project_id: all_projects.get(project_id, "Unknown Project") 
                   for project_id in used_project_ids if project_id in all_projects}
    
    return used_projects

def create_task_mapping(source_tasks, target_tasks, used_tasks=None):
    """Create a mapping between source and target tasks"""
    task_mapping = {}
    
    # If we have used_tasks, filter to only show those
    if used_tasks:
        source_tasks = {task_id: task_name for task_id, task_name in source_tasks.items() 
                       if task_id in used_tasks}
    
    print("\nTask mapping:")
    print("-" * 60)
    print("The following tasks need to be mapped from source to target:")
    
    # Flatten target tasks for easier selection
    flat_target_tasks = {}
    for project_tasks in target_tasks.values():
        flat_target_tasks.update(project_tasks)
    
    for source_id, source_name in source_tasks.items():
        print(f"\nSource task: {source_name}")
        
        # Try to find exact match first
        exact_match = None
        for target_id, target_name in flat_target_tasks.items():
            if target_name.lower() == source_name.lower():
                exact_match = target_id
                break
        
        if exact_match:
            print(f"Found exact match: {flat_target_tasks[exact_match]}")
            task_mapping[source_id] = exact_match
            continue
        
        # No exact match, show options
        print("Select target task to map to:")
        print("0. No mapping (skip this task)")
        
        # Create a sorted list of target tasks for display
        target_task_items = sorted(flat_target_tasks.items(), key=lambda x: x[1])
        
        for i, (target_id, target_name) in enumerate(target_task_items, 1):
            print(f"{i}. {target_name}")
        
        while True:
            try:
                choice = int(input("Enter your choice (0-{0}): ".format(len(flat_target_tasks))))
                if choice == 0:
                    print(f"Skipping task: {source_name}")
                    break
                elif 1 <= choice <= len(flat_target_tasks):
                    target_id = target_task_items[choice-1][0]
                    task_mapping[source_id] = target_id
                    print(f"Mapped '{source_name}' to '{flat_target_tasks[target_id]}'")
                    break
                else:
                    print(f"Please enter a number between 0 and {len(flat_target_tasks)}")
            except ValueError:
                print("Please enter a valid number")
    
    return task_mapping

def main():
    parser = argparse.ArgumentParser(description='Transfer time entries between Clockify workspaces')
    parser.add_argument('--api-key', required=True, help='API key for Clockify')
    parser.add_argument('--start-date', required=True, help='Start date (YYYY-MM-DD)')
    parser.add_argument('--end-date', help='End date (YYYY-MM-DD, optional)')
    parser.add_argument('--user-id', help='User ID')
    parser.add_argument('--separate-key', help='Use a different API key for target workspace')
    parser.add_argument('--show-entries', action='store_true', help='Show source time entries before transferring')
    parser.add_argument('--map-projects', action='store_true', help='Allow manual mapping of projects between workspaces')
    parser.add_argument('--map-tags', action='store_true', help='Allow manual mapping of tags between workspaces')
    parser.add_argument('--map-tasks', action='store_true', help='Allow manual mapping of tasks between workspaces')
    
    args = parser.parse_args()
    
    # Convert dates
    start_date = parse_date(args.start_date)
    
    # If end date is not provided, use today's date
    if args.end_date:
        end_date = parse_date(args.end_date)
    else:
        end_date = datetime.now().strftime("%Y-%m-%dT23:59:59Z")
    
    # Get workspaces from the source API key
    source_api_key = args.api_key
    source_workspaces = get_all_workspaces(source_api_key)
    
    if not source_workspaces:
        print("No workspaces found for the provided API key. Please check your API key and try again.")
        return
        
    # Let the user select the source workspace
    source_workspace = select_workspace(source_workspaces, "source")
    if not source_workspace:
        return
        
    # Determine if we're using a different API key for the target
    if args.separate_key:
        target_api_key = args.separate_key
        target_workspaces = get_all_workspaces(target_api_key)
        if not target_workspaces:
            print("No workspaces found for the target API key. Please check your target API key and try again.")
            return
    else:
        # Use the same API key for both source and target
        target_api_key = source_api_key
        target_workspaces = source_workspaces
        
        # If only one workspace exists, warn the user
        if len(target_workspaces) == 1:
            print("WARNING: Only one workspace found. You will be duplicating entries within the same workspace.")
            confirm = input("Do you want to continue and potentially create duplicate entries? (y/n): ")
            if confirm.lower() != 'y':
                print("Transfer cancelled.")
                return
    
    # Let the user select the target workspace
    target_workspace = select_workspace(target_workspaces, "target")
    if not target_workspace:
        return
        
    # Check if source and target workspaces are the same
    if source_workspace['id'] == target_workspace['id']:
        print("WARNING: Source and target workspaces are identical. This will create duplicate time entries.")
        double_check = input("Are you sure you want to continue and create duplicates? (y/n): ")
        if double_check.lower() != 'y':
            print("Transfer cancelled.")
            return
    
    # Display parameters for confirmation
    print(f"\nTransferring time entries from {args.start_date} to {args.end_date or 'today'}")
    print(f"Source workspace: {source_workspace['name']}")
    print(f"Target workspace: {target_workspace['name']}")
    
    # If the user wants to see the entries first
    if args.show_entries:
        source_headers = clockify_api.get_headers(source_api_key)
        user_id = args.user_id
        
        # If user_id is not specified, try to get the default user (your user)
        if not user_id:
            print("No user ID specified, trying to get the default user...")
            users = clockify_api.get_users(source_workspace['id'], source_headers)
            if users:
                    # Define your known user ID
                your_known_id = "630cff8c6d0ff956ef2a54ad"
                
                # First try to find your specific user ID
                found_your_id = False
                for user in users:
                    if user["id"] == your_known_id:
                        user_id = your_known_id
                        print(f"Found your user ID: {user.get('name', 'Unknown')} (ID: {user_id})")
                        found_your_id = True
                        break
                
                # If your ID wasn't found, fall back to finding any active user
                if not found_your_id:
                    for user in users:
                        if user.get("active", True):
                            user_id = user["id"]
                            print(f"Using user: {user.get('name', 'Unknown')} (ID: {user_id})")
                            break
            
            if not user_id and users:
                # If no active user found but users exist, show list of users
                print("\nAvailable users:")
                for i, user in enumerate(users, 1):
                    status = "Active" if user.get("active", True) else "Inactive"
                    print(f"{i}. {user.get('name', 'Unknown')} ({status}) - ID: {user['id']}")
                
                try:
                    choice = int(input("Select user (enter number): "))
                    if 1 <= choice <= len(users):
                        user_id = users[choice-1]["id"]
                    else:
                        print("Invalid selection. Proceeding without user selection.")
                except ValueError:
                    print("Invalid input. Proceeding without user selection.")
        
        # Display the time entries if a user_id is available
        if user_id:
            display_time_entries(source_workspace['id'], user_id, start_date, end_date, source_headers)
        else:
            print("No user ID available. Cannot display time entries.")
    
    # User confirmation
    confirm = input("\nDo you want to continue with the transfer? (y/n): ")
    if confirm.lower() != 'y':
        print("Transfer cancelled.")
        return
    
    # Determine the user_id for the transfer
    transfer_user_id = args.user_id
    # If no user_id is specified but we have a source workspace, try to find your ID
    if not transfer_user_id:
        source_headers = clockify_api.get_headers(source_api_key)
        users = clockify_api.get_users(source_workspace['id'], source_headers)
        your_known_id = "630cff8c6d0ff956ef2a54ad"
        
        # Try to find your user ID in the list
        for user in users:
            if user["id"] == your_known_id:
                transfer_user_id = your_known_id
                print(f"Using your ID: {your_known_id} for transfer")
                break
    
    # Project, tag, and task mapping
    project_mapping = None
    tag_mapping = None
    task_mapping = None
    
    # Get headers for API calls
    source_headers = clockify_api.get_headers(source_api_key)
    target_headers = clockify_api.get_headers(target_api_key)
    
    # Get time entries to determine what's actually used
    time_entries = None
    used_tags = None
    used_tasks = None
    
    if args.map_tags or args.map_tasks:
        # First get all entries to determine which tags/tasks are actually used
        time_entries = clockify_api.get_time_entries(
            source_workspace['id'], 
            transfer_user_id, 
            start_date, 
            end_date, 
            source_headers
        )
        
        if time_entries:
            # For tag mapping, get all tags and filter to used ones
            if args.map_tags:
                all_tags = get_tags(source_workspace['id'], source_headers)
                used_tags = get_used_tags(time_entries, all_tags)
            
            # For task mapping, get all tasks and filter to used ones
            if args.map_tasks:
                all_tasks = {}
                source_projects = clockify_api.get_projects(source_workspace['id'], source_headers)
                for project_id in source_projects.keys():
                    project_tasks = get_tasks(source_workspace['id'], project_id, source_headers)
                    if project_tasks:
                        all_tasks[project_id] = project_tasks
                
                used_tasks = get_used_tasks(time_entries, all_tasks)
    
    # If project mapping is requested
    if args.map_projects:
        source_projects = clockify_api.get_projects(source_workspace['id'], source_headers)
        target_projects = clockify_api.get_projects(target_workspace['id'], target_headers)
        
        # Filter to only show used projects if we have time entries
        used_source_projects = None
        if time_entries:
            used_source_projects = get_used_projects(time_entries, source_projects)
            
        project_mapping = create_project_mapping(source_projects, target_projects, used_source_projects)
    
    # If tag mapping is requested
    if args.map_tags:
        source_tags = get_tags(source_workspace['id'], source_headers)
        target_tags = get_tags(target_workspace['id'], target_headers)
        tag_mapping = create_tag_mapping(source_tags, target_tags, used_tags)
    
    # If task mapping is requested
    if args.map_tasks:
        # Get source tasks (flattened for mapping)
        source_tasks_flat = {}
        source_projects = clockify_api.get_projects(source_workspace['id'], source_headers)
        for project_id in source_projects.keys():
            project_tasks = get_tasks(source_workspace['id'], project_id, source_headers)
            source_tasks_flat.update(project_tasks)
        
        # Get target tasks by project
        target_tasks = {}
        target_projects = clockify_api.get_projects(target_workspace['id'], target_headers)
        for project_id in target_projects.keys():
            project_tasks = get_tasks(target_workspace['id'], project_id, target_headers)
            if project_tasks:
                target_tasks[project_id] = project_tasks
        
        # Create task mapping
        task_mapping = create_task_mapping(source_tasks_flat, target_tasks, used_tasks)
    
    # Perform the transfer
    results = clockify_api.transfer_time_entries(
        source_api_key=source_api_key,
        target_api_key=target_api_key,
        start_date=start_date,
        end_date=end_date,
        user_id=transfer_user_id,
        source_workspace_id=source_workspace['id'],
        target_workspace_id=target_workspace['id'],
        project_mapping=project_mapping,
        tag_mapping=tag_mapping,
        task_mapping=task_mapping
    )
    
    # Display results
    if results.get("success") == False:
        print(f"Error: {results.get('error', 'An unknown error occurred')}")
        return
    
    print("\nTransfer results:")
    print(f"Total entries: {results['total']}")
    print(f"Successful: {results['success']}")
    print(f"Failed: {results['failures']}")
    
    if results['errors']:
        print("\nErrors encountered:")
        for error in results['errors'][:10]:  # Display first 10 errors
            print(f"- {error}")
        
        if len(results['errors']) > 10:
            print(f"... and {len(results['errors']) - 10} more errors.")

if __name__ == "__main__":
    main()