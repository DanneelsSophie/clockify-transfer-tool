# Clockify API Integration Documentation

## Overview

The Clockify Transfer Tool interacts with the [Clockify API](https://clockify.me/developers-api) to retrieve and create time entries, projects, tags, and other data. This document explains how the tool uses the API and how you can extend the functionality.

## API Endpoints Used

The tool uses the following Clockify API endpoints:

### Workspaces

- **GET /api/v1/workspaces**
  - Used to list all workspaces accessible with the provided API key
  - Permissions required: Read access to workspaces

### Users

- **GET /api/v1/workspaces/{workspaceId}/users**
  - Used to retrieve all users in a workspace
  - Permissions required: Workspace admin or management rights
  - Note: Regular users can only see their own user data

### Projects

- **GET /api/v1/workspaces/{workspaceId}/projects**
  - Used to retrieve all projects in a workspace
  - Permissions required: Read access to projects

### Tags

- **GET /api/v1/workspaces/{workspaceId}/tags**
  - Used to retrieve all tags in a workspace
  - Permissions required: Read access to tags

### Tasks

- **GET /api/v1/workspaces/{workspaceId}/projects/{projectId}/tasks**
  - Used to retrieve all tasks for a specific project
  - Permissions required: Read access to projects and tasks

### Time Entries

- **GET /api/v1/workspaces/{workspaceId}/user/{userId}/time-entries**
  - Used to retrieve time entries for a specific user
  - Permissions required: Read access to time entries (admin for other users' entries)
  - Parameters:
    - `start`: ISO 8601 datetime to filter entries starting after this time
    - `end`: ISO 8601 datetime to filter entries ending before this time

- **GET /api/v1/workspaces/{workspaceId}/user/me/time-entries**
  - Used to retrieve time entries for the current user
  - Permissions required: Read access to your own time entries
  - Same parameters as above

- **POST /api/v1/workspaces/{workspaceId}/time-entries**
  - Used to create a new time entry in the workspace
  - Permissions required: Write access to time entries
  - Payload example:
    ```json
    {
      "start": "2023-01-01T09:00:00Z",
      "end": "2023-01-01T17:00:00Z",
      "description": "Working on project",
      "projectId": "project123",
      "taskId": "task456",
      "tagIds": ["tag789"],
      "billable": true
    }
    ```

## Authentication

All API calls require an API key which should be included in the `X-Api-Key` header. The API key can be generated in the Clockify user settings.

```python
headers = {"Content-Type": "application/json", "X-Api-Key": "your-api-key"}
```

## Error Handling

The API integration includes robust error handling:

- **Network errors**: The tool catches and reports network-related errors
- **API errors**: HTTP status codes are checked and appropriate error messages are displayed
- **Rate limiting**: The tool doesn't currently implement retry logic for rate limiting
- **Permissions**: Detailed error messages are shown for 403 Forbidden responses

## Response Structure

Most API responses are JSON objects or arrays with the following structure:

### Workspace
```json
{
  "id": "workspace123",
  "name": "My Workspace",
  "hourlyRate": {
    "amount": 0,
    "currency": "USD"
  }
}
```

### Project
```json
{
  "id": "project123",
  "name": "My Project",
  "clientId": "client123",
  "workspaceId": "workspace123",
  "billable": true,
  "color": "#f44336"
}
```

### Time Entry
```json
{
  "id": "entry123",
  "description": "Task description",
  "tagIds": ["tag123"],
  "projectId": "project123",
  "taskId": "task123",
  "timeInterval": {
    "start": "2023-01-01T09:00:00Z",
    "end": "2023-01-01T17:00:00Z"
  },
  "billable": true,
  "workspaceId": "workspace123"
}
```

## Extending the API Integration

If you want to extend the API integration to support additional features:

### Adding Support for New Endpoints

1. Add a new function to `clockify_api.py`
2. Follow the pattern of existing functions:
   - Use `make_api_call()` for consistent error handling
   - Provide clear documentation
   - Return processed data in a consistent format

Example:

```python
def get_clients(workspace_id, headers):
    """Get all clients from a workspace"""
    url = f"https://api.clockify.me/api/v1/workspaces/{workspace_id}/clients"
    clients = make_api_call(url, headers) or []
    return {client["id"]: client["name"] for client in clients}
```

### Adding Bulk Operations

To improve performance for large operations:

1. Use the `page` and `page-size` query parameters for listing endpoints
2. Consider implementing batch processing for large date ranges
3. Implement pagination handling for endpoints that return many results

Example:

```python
def get_all_projects(workspace_id, headers):
    """Get all projects with pagination handling"""
    url = f"https://api.clockify.me/api/v1/workspaces/{workspace_id}/projects"
    all_projects = []
    page = 1
    page_size = 50
    
    while True:
        params = {"page": page, "page-size": page_size}
        projects = make_api_call(url, headers, params=params) or []
        
        if not projects:
            break
            
        all_projects.extend(projects)
        
        if len(projects) < page_size:
            break
            
        page += 1
    
    return {project["id"]: project["name"] for project in all_projects}
```

## API Limitations

Be aware of these Clockify API limitations:

1. **Rate limiting**: The API has rate limits that are not currently handled by the tool
2. **Maximum date range**: While not explicitly limited, very large date ranges may cause timeouts
3. **Project limit**: By default, the API returns a maximum of 50 projects per page
4. **Admin permissions**: Some operations require admin access to the workspace

## Further Resources

- [Clockify API Documentation](https://clockify.me/developers-api)
- [Clockify API Examples](https://github.com/clockify/clockify-api)
