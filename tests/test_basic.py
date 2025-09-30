"""
Comprehensive test cases for the Clockify Transfer Tool

Run these tests with pytest:
pytest -v test_basic.py

Note: These tests use mock responses and do not make actual API calls.
"""

import os
import sys
import pytest
from unittest.mock import patch, MagicMock, call
from datetime import datetime, timedelta
from io import StringIO

# Add parent directory to path to import transfer_time_entries
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import transfer_time_entries
import clockify_api

class TestClockifyTransfer:
    """Test class for Clockify Transfer Tool."""
    
    def setup_method(self):
        """Setup test fixtures."""
        self.mock_workspaces = [
            {"id": "workspace1", "name": "Development"},
            {"id": "workspace2", "name": "Marketing"}
        ]
        
        self.mock_users = [
            {"id": "user1", "name": "John Doe", "active": True},
            {"id": "user2", "name": "Jane Smith", "active": False},
            {"id": "630cff8c6d0ff956ef2a54ad", "name": "Test User", "active": True}
        ]
        
        self.mock_projects = {
            "project1": "Website Redesign",
            "project2": "Mobile App",
            "project3": "Internal Tools"
        }
        
        self.mock_tags = {
            "tag1": "Feature",
            "tag2": "Bug",
            "tag3": "Documentation"
        }
        
        self.mock_tasks = {
            "project1": {
                "task1": "Frontend",
                "task2": "Backend"
            },
            "project2": {
                "task3": "UI Design",
                "task4": "API Integration"
            }
        }
        
        self.mock_time_entries = [
            {
                "id": "entry1",
                "description": "Working on homepage",
                "projectId": "project1",
                "taskId": "task1",
                "tagIds": ["tag1", "tag3"],
                "timeInterval": {
                    "start": "2023-01-01T09:00:00Z",
                    "end": "2023-01-01T12:30:00Z"
                },
                "billable": True
            },
            {
                "id": "entry2",
                "description": "Bug fixing",
                "projectId": "project2",
                "taskId": "task3",
                "tagIds": ["tag2"],
                "timeInterval": {
                    "start": "2023-01-01T13:30:00Z",
                    "end": "2023-01-01T17:00:00Z"
                },
                "billable": False
            }
        ]
    
    @patch('transfer_time_entries.clockify_api.get_headers')
    @patch('transfer_time_entries.clockify_api.make_api_call')
    def test_get_workspaces(self, mock_make_api_call, mock_get_headers):
        """Test retrieving workspaces."""
        # Setup mocks
        mock_headers = {"X-Api-Key": "test_api_key"}
        mock_get_headers.return_value = mock_headers
        mock_make_api_call.return_value = self.mock_workspaces
        
        # Call function
        api_key = "test_api_key"
        workspaces = transfer_time_entries.get_all_workspaces(api_key)
        
        # Assert
        mock_get_headers.assert_called_once_with(api_key)
        mock_make_api_call.assert_called_once_with(
            "https://api.clockify.me/api/v1/workspaces", 
            mock_headers
        )
        assert len(workspaces) == 2
        assert workspaces[0]["name"] == "Development"
        assert workspaces[1]["name"] == "Marketing"
    
    @patch('builtins.input')
    def test_select_workspace(self, mock_input):
        """Test workspace selection."""
        # Setup mock
        mock_input.return_value = "1"
        
        # Call function
        result = transfer_time_entries.select_workspace(self.mock_workspaces, "source")
        
        # Assert
        assert result == self.mock_workspaces[0]
        
        # Test with invalid input then valid input
        mock_input.side_effect = ["invalid", "0", "3", "2"]
        result = transfer_time_entries.select_workspace(self.mock_workspaces, "target")
        assert result == self.mock_workspaces[1]
    
    def test_parse_date_valid(self):
        """Test date parsing with valid input."""
        # Test regular date format
        result = transfer_time_entries.parse_date("2023-01-01")
        assert result == "2023-01-01T00:00:00Z"
        
        # Test with ISO format (should remain unchanged)
        iso_date = "2023-01-01T12:00:00Z"
        result = transfer_time_entries.parse_date(iso_date)
        assert result == iso_date
    
    def test_parse_date_invalid(self):
        """Test date parsing with invalid input."""
        with pytest.raises(ValueError, match="Invalid date format"):
            transfer_time_entries.parse_date("01/01/2023")
    
    @patch('transfer_time_entries.get_tags')
    def test_get_used_tags(self, mock_get_tags):
        """Test filtering used tags from time entries."""
        # Setup
        all_tags = {"tag1": "Feature", "tag2": "Bug", "tag3": "Documentation", "tag4": "Unused"}
        
        # Call function
        result = transfer_time_entries.get_used_tags(self.mock_time_entries, all_tags)
        
        # Assert
        assert len(result) == 3
        assert "tag1" in result
        assert "tag2" in result
        assert "tag3" in result
        assert "tag4" not in result
    
    @patch('transfer_time_entries.get_tasks')
    def test_get_used_tasks(self, mock_get_tasks):
        """Test filtering used tasks from time entries."""
        # Setup
        flat_tasks = {
            "task1": "Frontend",
            "task2": "Backend",
            "task3": "UI Design", 
            "task4": "API Integration",
            "task5": "Unused Task"
        }
        all_projects_tasks = {
            "project1": {"task1": "Frontend", "task2": "Backend", "task5": "Unused Task"},
            "project2": {"task3": "UI Design", "task4": "API Integration"}
        }
        
        # Call function
        result = transfer_time_entries.get_used_tasks(self.mock_time_entries, all_projects_tasks)
        
        # Assert
        assert len(result) == 2
        assert "task1" in result
        assert "task3" in result
        assert "task5" not in result
    
    def test_get_used_projects(self):
        """Test filtering used projects from time entries."""
        # Setup
        all_projects = {
            "project1": "Website Redesign",
            "project2": "Mobile App",
            "project3": "Internal Tools",
            "project4": "Unused Project"
        }
        
        # Call function
        result = transfer_time_entries.get_used_projects(self.mock_time_entries, all_projects)
        
        # Assert
        assert len(result) == 2
        assert "project1" in result
        assert "project2" in result
        assert "project4" not in result
    
    @patch('builtins.input')
    def test_create_project_mapping(self, mock_input):
        """Test project mapping creation."""
        # Setup
        source_projects = {"project1": "Website", "project2": "Mobile App"}
        target_projects = {"target1": "Website", "target2": "Desktop App"}
        mock_input.return_value = "1"  # Select first option
        
        # Call function - with exact match for first project
        result = transfer_time_entries.create_project_mapping(source_projects, target_projects)
        
        # Assert - First project should map automatically due to name match
        assert "project1" in result
        assert result["project1"] == "target1"
    
    @patch('clockify_api.make_api_call')
    def test_add_time_entry(self, mock_make_api_call):
        """Test adding a time entry."""
        # Setup
        workspace_id = "workspace1"
        headers = {"X-Api-Key": "test_api_key"}
        time_entry_data = {
            "start": "2023-01-01T09:00:00Z",
            "end": "2023-01-01T17:00:00Z",
            "description": "Testing",
            "projectId": "project1",
            "tagIds": ["tag1"]
        }
        mock_response = {"id": "new_entry", "description": "Testing"}
        mock_make_api_call.return_value = mock_response
        
        # Call function
        result = clockify_api.add_time_entry(workspace_id, time_entry_data, headers)
        
        # Assert
        assert result == mock_response
        mock_make_api_call.assert_called_once_with(
            f"https://api.clockify.me/api/v1/workspaces/{workspace_id}/time-entries",
            headers,
            method="POST",
            json_data=time_entry_data
        )
    
    @patch('clockify_api.make_api_call')
    @patch('clockify_api.get_headers')
    def test_transfer_time_entries(self, mock_get_headers, mock_make_api_call):
        """Test transferring time entries between workspaces."""
        # Setup mocks
        source_headers = {"X-Api-Key": "source_key"}
        target_headers = {"X-Api-Key": "target_key"}
        mock_get_headers.side_effect = [source_headers, target_headers]
        
        # Mock API responses
        def api_response_side_effect(*args, **kwargs):
            url = args[0]
            headers = args[1]
            method = kwargs.get('method')
            
            if 'users' in url:
                return self.mock_users
            elif 'projects' in url:
                return list({'id': k, 'name': v} for k, v in self.mock_projects.items())
            elif 'time-entries' in url:
                if method == "POST":
                    return {"id": "new_entry"}
                else:
                    return self.mock_time_entries
            elif 'workspaces' in url and len(args) == 2:
                return [{"id": "workspace1", "name": "Test"}]
            
            return None
            
        mock_make_api_call.side_effect = api_response_side_effect
        
        # Call function with minimal parameters
        result = clockify_api.transfer_time_entries(
            source_api_key="source_key",
            target_api_key="target_key",
            start_date="2023-01-01T00:00:00Z",
            end_date="2023-01-02T00:00:00Z"
        )
        
        # Assert results
        assert result["success"] == 2  # Two entries transferred
        assert result["failures"] == 0
        assert result["total"] == 2
        
        # Test with specified workspace IDs and project mapping
        project_mapping = {"project1": "target_project1", "project2": "target_project2"}
        result = clockify_api.transfer_time_entries(
            source_api_key="source_key",
            target_api_key="target_key",
            start_date="2023-01-01T00:00:00Z",
            end_date="2023-01-02T00:00:00Z",
            source_workspace_id="source_workspace",
            target_workspace_id="target_workspace",
            project_mapping=project_mapping
        )
        
        assert result["success"] == 2
