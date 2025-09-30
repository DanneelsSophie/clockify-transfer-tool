import requests


def get_headers(api_key):
    return {"Content-Type": "application/json", "X-Api-Key": api_key}


def make_api_call(url, headers, params=None, method="GET", json_data=None):
    try:
        if method == "GET":
            response = requests.get(url, headers=headers, params=params)
        elif method == "POST":
            response = requests.post(url, headers=headers, json=json_data)
        
        # Print detailed debug info for any 403 errors
        if response.status_code == 403:
            print("\nAccess Denied (403 Forbidden)")
            print(f"URL: {url}")
            print(f"Method: {method}")
            print(f"API Key (last 4 chars): ...{headers.get('X-Api-Key', '')[-4:] if headers.get('X-Api-Key') else 'Not provided'}")
            print(f"Parameters: {params}")
            print("Possible causes:")
            print("1. The API key doesn't have permission to access this resource")
            print("2. You're trying to access time entries for another user (need admin permissions)")
            print("3. The workspace ID is incorrect or not accessible with this API key")
            print("4. The user_id parameter might be incorrect")
            
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error during API call: {e}")
        return None


def get_workspaces(headers):
    url = "https://api.clockify.me/api/v1/workspaces"
    workspaces = make_api_call(url, headers)

    return workspaces[0]["id"] if workspaces else None


def get_users(workspace_id, headers):
    url = f"https://api.clockify.me/api/v1/workspaces/{workspace_id}/users"
    return make_api_call(url, headers) or []


def get_projects(workspace_id, headers):
    url = f"https://api.clockify.me/api/v1/workspaces/{workspace_id}/projects"
    params = {"page": 1, "page-size": 400}
    projects = make_api_call(url, headers, params)

    if projects:
        return {project["id"]: project["name"] for project in projects}
    return {}


def get_time_entries(workspace_id, user_id, start_date, end_date, headers):
    """
    Try different approaches to get time entries, to handle different permissions:
    1. First try with the specific user endpoint
    2. If that fails, try with the current user endpoint
    """
    # Try to use the specific user endpoint
    url = (
        f"https://api.clockify.me/api/v1/workspaces/{workspace_id}/"
        f"user/{user_id}/time-entries"
    )
    params = {"start": start_date, "end": end_date}
    result = make_api_call(url, headers, params)
    
    # If that fails, try the "me" endpoint for current user
    if result is None:
        print("Could not access time entries with the specified user ID. Trying with current user...")
        url = (
            f"https://api.clockify.me/api/v1/workspaces/{workspace_id}/user/me/time-entries"
        )
        result = make_api_call(url, headers, params)
        
        if result is None:
            # As a last resort, try the general time entries endpoint
            print("Trying with general time entries endpoint...")
            url = f"https://api.clockify.me/api/v1/workspaces/{workspace_id}/time-entries"
            result = make_api_call(url, headers, params)
            
    return result or []


def add_time_entry(workspace_id, time_entry_data, headers):
    """
    Add a time entry to the specified workspace.
    
    Args:
        workspace_id (str): Target workspace ID
        time_entry_data (dict): Time entry data to add
        headers (dict): Headers with API key
        
    Returns:
        dict: Data of the created time entry or None if failed
    """
    url = f"https://api.clockify.me/api/v1/workspaces/{workspace_id}/time-entries"
    return make_api_call(url, headers, method="POST", json_data=time_entry_data)


def transfer_time_entries(source_api_key, target_api_key, start_date, end_date, user_id=None, 
                         source_workspace_id=None, target_workspace_id=None,
                         project_mapping=None, tag_mapping=None, task_mapping=None):
    """
    Transfer time entries from one workspace to another.
    
    Args:
        source_api_key (str): API key of the source workspace
        target_api_key (str): API key of the target workspace
        start_date (str): Start date in ISO format (YYYY-MM-DDTHH:MM:SSZ)
        end_date (str): End date in ISO format (YYYY-MM-DDTHH:MM:SSZ)
        user_id (str, optional): ID of the user whose entries should be transferred.
                                If None, the user associated with the API key is used.
        source_workspace_id (str, optional): ID of the source workspace.
                                          If None, the default workspace will be used.
        target_workspace_id (str, optional): ID of the target workspace.
                                          If None, the default workspace will be used.
        project_mapping (dict, optional): Mapping from source project IDs to target project IDs.
        tag_mapping (dict, optional): Mapping from source tag IDs to target tag IDs.
                                
    Returns:
        dict: Summary of the transfer with the number of entries transferred and any errors
    """
    # Get headers for both workspaces
    source_headers = get_headers(source_api_key)
    target_headers = get_headers(target_api_key)
    
    # Get workspace IDs if not provided
    if source_workspace_id is None:
        source_workspace_id = get_workspaces(source_headers)
    
    if target_workspace_id is None:
        target_workspace_id = get_workspaces(target_headers)
    
    if not source_workspace_id or not target_workspace_id:
        return {"success": False, "error": "Unable to retrieve workspaces"}
    
    # If user_id is not specified, get the user associated with the API key
    if not user_id:
        # Get all users and find the one with "isActive": true
        users = get_users(source_workspace_id, source_headers)
        if not users:
            return {"success": False, "error": "No users found"}
        
        for user in users:
            if user.get("active", True):  # By default, consider the user as active
                user_id = user["id"]
                break
        
        if not user_id:
            return {"success": False, "error": "Unable to find an active user"}
    
    # Get time entries from the source workspace
    time_entries = get_time_entries(source_workspace_id, user_id, start_date, end_date, source_headers)
    
    if not time_entries:
        return {"success": False, "error": "No time entries found in the specified period"}
    
    # Get projects from both workspaces
    source_projects = get_projects(source_workspace_id, source_headers)
    target_projects = get_projects(target_workspace_id, target_headers)
    
    # Get tags from both workspaces if tag mapping is needed
    source_tags = {}
    target_tags = {}
    
    # Create automatic project mapping if not provided
    if project_mapping is None:
        project_mapping = {}
        # Try to match projects by name (case insensitive)
        for source_id, source_name in source_projects.items():
            for target_id, target_name in target_projects.items():
                if source_name.lower() == target_name.lower():
                    project_mapping[source_id] = target_id
                    break
    
    # Create automatic tag mapping if not provided
    if tag_mapping is None:
        tag_mapping = {}
    
    results = {
        "total": len(time_entries),
        "success": 0,
        "failures": 0,
        "errors": []
    }
    
    for entry in time_entries:
        try:
            # Prepare data for time entry
            new_entry = {
                "start": entry["timeInterval"]["start"],
                "description": entry.get("description", ""),
                "billable": entry.get("billable", False),
            }
            
            # Add end if present (for completed entries)
            if "end" in entry["timeInterval"]:
                new_entry["end"] = entry["timeInterval"]["end"]
            
            # Handle project if present
            if "projectId" in entry and entry["projectId"] in project_mapping:
                new_entry["projectId"] = project_mapping[entry["projectId"]]
                
            # Handle tags if present
            if "tagIds" in entry and entry["tagIds"] and tag_mapping:
                new_entry["tagIds"] = []
                for tag_id in entry["tagIds"]:
                    if tag_id in tag_mapping:
                        new_entry["tagIds"].append(tag_mapping[tag_id])
            
            # Handle tasks if present
            if "taskId" in entry and task_mapping and entry["taskId"] in task_mapping:
                new_entry["taskId"] = task_mapping[entry["taskId"]]
            
            # Add entry in the target workspace
            result = add_time_entry(target_workspace_id, new_entry, target_headers)
            
            if result:
                results["success"] += 1
            else:
                results["failures"] += 1
                results["errors"].append(f"Failed for entry: {entry.get('description', 'No description')}")
                
        except Exception as e:
            results["failures"] += 1
            results["errors"].append(f"Error: {str(e)}")
    
    return results
