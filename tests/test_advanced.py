"""
Advanced test cases for the Clockify Transfer Tool

These tests cover more complex scenarios like:
- Error handling
- Edge cases
- Integration of multiple components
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

class TestErrorHandling:
    """Test class for error handling scenarios."""
    
    @patch('clockify_api.make_api_call')
    def test_api_failure_handling(self, mock_make_api_call):
        """Test handling of API failures."""
        # Setup - API call returns None (failure)
        mock_make_api_call.return_value = None
        
        # Test getting workspaces
        headers = {"X-Api-Key": "invalid_key"}
        result = clockify_api.get_workspaces(headers)
        
        # Assert - Should return None on API failure
        assert result is None
        mock_make_api_call.assert_called_once()
    
    @patch('clockify_api.make_api_call')
    def test_transfer_with_no_time_entries(self, mock_make_api_call):
        """Test transfer when no time entries are found."""
        # Setup - Mock sequence of API responses
        mock_make_api_call.side_effect = [
            [{"id": "workspace1"}],  # get_workspaces
            [{"id": "workspace1"}],  # get_workspaces
            [{"id": "user1", "active": True}],  # get_users
            []  # get_time_entries - empty result
        ]
        
        # Call transfer function
        result = clockify_api.transfer_time_entries(
            source_api_key="test_key",
            target_api_key="test_key",
            start_date="2023-01-01T00:00:00Z",
            end_date="2023-01-02T00:00:00Z"
        )
        
        # Assert - Should return error when no entries found
        assert result["success"] is False
        assert "No time entries found" in result["error"]
    
    @patch('clockify_api.make_api_call')
    def test_error_in_entry_creation(self, mock_make_api_call):
        """Test handling errors during time entry creation."""
        # Setup - Mock API responses
        workspace_response = [{"id": "workspace1"}]
        users_response = [{"id": "user1", "active": True}]
        time_entries = [
            {
                "id": "entry1",
                "description": "Valid entry",
                "timeInterval": {
                    "start": "2023-01-01T09:00:00Z",
                    "end": "2023-01-01T17:00:00Z"
                }
            },
            {
                "id": "entry2",
                "description": "Error entry",
                "timeInterval": {
                    "start": "2023-01-01T09:00:00Z",
                    "end": "2023-01-01T17:00:00Z"
                }
            }
        ]
        projects_response = []
        
        # Mock API call side effects - first call succeeds, second fails
        api_call_results = [
            workspace_response,  # get_workspaces (source)
            workspace_response,  # get_workspaces (target)
            users_response,  # get_users
            time_entries,  # get_time_entries
            projects_response,  # get_projects (source)
            projects_response,  # get_projects (target)
            {"id": "new_entry1"},  # First add_time_entry succeeds
            None  # Second add_time_entry fails
        ]
        mock_make_api_call.side_effect = api_call_results
        
        # Call transfer function
        result = clockify_api.transfer_time_entries(
            source_api_key="test_key",
            target_api_key="test_key",
            start_date="2023-01-01T00:00:00Z",
            end_date="2023-01-02T00:00:00Z"
        )
        
        # Assert - Should show 1 success and 1 failure
        assert result["success"] == 1
        assert result["failures"] == 1
        assert result["total"] == 2
        assert len(result["errors"]) == 1

class TestEdgeCases:
    """Test class for edge cases and special scenarios."""
    
    def test_parse_date_with_iso_format(self):
        """Test parsing a date that's already in ISO format."""
        # ISO format input should be returned unchanged
        iso_date = "2023-01-01T12:34:56Z"
        result = transfer_time_entries.parse_date(iso_date)
        assert result == iso_date
    
    @patch('clockify_api.make_api_call')
    def test_empty_workspace_list(self, mock_make_api_call):
        """Test behavior when no workspaces are found."""
        # Setup - Empty workspace list
        mock_make_api_call.return_value = []
        
        # Call function
        api_key = "test_api_key"
        headers = clockify_api.get_headers(api_key)
        workspaces = transfer_time_entries.get_all_workspaces(api_key)
        
        # Assert - Should return empty list
        assert workspaces == []
    
    @patch('builtins.input')
    def test_select_workspace_empty_list(self, mock_input):
        """Test workspace selection with empty list."""
        # Call function with empty list
        result = transfer_time_entries.select_workspace([], "source")
        
        # Assert - Should return None
        assert result is None
        mock_input.assert_not_called()

class TestIntegrationScenarios:
    """Test class for integration between components."""
    
    @patch('transfer_time_entries.get_tags')
    @patch('transfer_time_entries.get_tasks')
    @patch('transfer_time_entries.clockify_api.get_projects')
    @patch('transfer_time_entries.clockify_api.get_time_entries')
    def test_display_time_entries_integration(self, mock_get_entries, mock_get_projects, 
                                             mock_get_tasks, mock_get_tags):
        """Test display_time_entries integration with other functions."""
        # Setup mocks
        mock_entries = [
            {
                "id": "entry1",
                "description": "Test entry",
                "projectId": "project1",
                "taskId": "task1",
                "tagIds": ["tag1"],
                "timeInterval": {
                    "start": "2023-01-01T09:00:00Z",
                    "end": "2023-01-01T17:00:00Z"
                }
            }
        ]
        mock_get_entries.return_value = mock_entries
        
        mock_projects = {"project1": "Test Project"}
        mock_get_projects.return_value = mock_projects
        
        mock_tasks_by_project = {"project1": {"task1": "Test Task"}}
        mock_get_tasks.return_value = mock_tasks_by_project["project1"]
        
        mock_tags = {"tag1": "Test Tag"}
        mock_get_tags.return_value = mock_tags
        
        # Call function
        with patch('sys.stdout', new=StringIO()) as fake_stdout:
            result = transfer_time_entries.display_time_entries(
                workspace_id="workspace1",
                user_id="user1",
                start_date="2023-01-01T00:00:00Z",
                end_date="2023-01-02T00:00:00Z",
                headers={"X-Api-Key": "test_key"}
            )
        
        # Assert
        assert result is True
        mock_get_entries.assert_called_once()
        mock_get_projects.assert_called_once()
        mock_get_tags.assert_called_once()
        
        # Verify output contains expected data
        output = fake_stdout.getvalue()
        assert "Test Project" in output
        assert "Test Tag" in output
        assert "Test Task" in output
        assert "Test entry" in output
