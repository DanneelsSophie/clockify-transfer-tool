# Clockify Transfer Tool - Usage Documentation

## Introduction

Clockify Transfer Tool is a command-line utility that makes it easy to transfer time entries between different Clockify workspaces. This tool is particularly useful for:

- Duplicating time entries between workspaces within the same company
- Migrating data from one Clockify account to another
- Synchronizing time entries between personal and professional accounts
- Creating backups of time entries

## Project Architecture

The project is structured as follows:

```
clockify-transfer-tool/
├── transfer_time_entries.py    # Main script
├── clockify_api.py             # Clockify API interaction module
├── requirements.txt            # Python dependencies
├── examples/                   # Usage examples
│   ├── basic_transfer.py       # Basic usage example
│   ├── advanced_transfer.py    # Advanced features example
│   └── batch_transfer.py       # Batch processing example
├── docs/                       # Documentation
├── tests/                      # Unit and integration tests
├── LICENSE                     # MIT License
├── README.md                   # Main documentation
└── CONTRIBUTING.md             # Contribution guide
```

## How It Works

The script operates in several steps:

1. **Authentication**: Connect to the Clockify API using the provided API key(s)
2. **Workspace Selection**: Retrieve and select source and target workspaces
3. **Data Retrieval**: Get time entries from the source workspace
4. **Mapping**: Create associations between projects, tasks, and tags between workspaces
5. **Transfer**: Create new time entries in the target workspace

## Detailed Usage Guide

### Getting a Clockify API Key

1. Log in to your Clockify account
2. Go to "Profile Settings"
3. Scroll down to the "API" section
4. Click "Generate API Key"

### Script Options

The script accepts several options to customize the transfer process:

| Option | Description | Required? |
|--------|-------------|-----------|
| `--api-key` | Main API key for Clockify | Yes |
| `--start-date` | Start date in YYYY-MM-DD format | Yes |
| `--end-date` | End date in YYYY-MM-DD format | No (defaults to current date) |
| `--separate-key` | Different API key for target workspace | No |
| `--user-id` | ID of specific user whose entries should be transferred | No |
| `--show-entries` | Display time entries before transferring | No |
| `--map-projects` | Enable manual project mapping | No |
| `--map-tags` | Enable manual tag mapping | No |
| `--map-tasks` | Enable manual task mapping | No |

### Basic Usage

To transfer your time entries from the last week to another workspace:

```bash
python3 transfer_time_entries.py \
    --api-key "YOUR_API_KEY" \
    --start-date "2023-01-01" \
    --end-date "2023-01-07"
```

### Advanced Usage

To transfer time entries between different Clockify accounts with manual project and tag mapping:

```bash
python3 transfer_time_entries.py \
    --api-key "YOUR_SOURCE_API_KEY" \
    --separate-key "YOUR_TARGET_API_KEY" \
    --start-date "2023-01-01" \
    --end-date "2023-01-31" \
    --show-entries \
    --map-projects \
    --map-tags
```

### Feature Details

#### Project, Tag, and Task Mapping

When using `--map-projects`, `--map-tags`, or `--map-tasks` options, the script will:

1. Display all projects/tags/tasks from the source workspace
2. Allow you to select corresponding items in the target workspace
3. Automatically map items with identical names
4. Let you skip mapping specific items if needed

This is useful when:
- Projects, tags, or tasks have different names in the source and target workspaces
- You want to consolidate multiple source projects into a single target project
- You want to reorganize your time entries during the transfer

#### User Selection

By default, the script tries to:
1. Find the user associated with your API key
2. Find active users in the workspace

You can specify a user ID explicitly with the `--user-id` option if you know it:

```bash
python3 transfer_time_entries.py \
    --api-key "YOUR_API_KEY" \
    --start-date "2023-01-01" \
    --user-id "630cff8c6d0ff956ef2a54ad"
```

## Common Workflows

### Migrating from Personal to Work Account

```bash
python3 transfer_time_entries.py \
    --api-key "PERSONAL_API_KEY" \
    --separate-key "WORK_API_KEY" \
    --start-date "2023-01-01" \
    --end-date "2023-01-31" \
    --map-projects \
    --map-tags
```

### Backing Up Time Entries

```bash
python3 transfer_time_entries.py \
    --api-key "YOUR_API_KEY" \
    --start-date "2023-01-01" \
    --end-date "2023-12-31"
```

### Batch Processing (Weekly Transfers)

For automating regular transfers, see the `batch_transfer.py` example, which demonstrates how to:
1. Split large date ranges into smaller chunks
2. Process multiple users
3. Handle transfers without interactive prompts

## Troubleshooting

### Common Errors

1. **403 Forbidden Error**: 
   - Verify your API key has the necessary permissions
   - Ensure you have access to the specified workspaces
   - Check if you're trying to access another user's time entries without admin rights

2. **"No module named 'requests'"**:
   - Install dependencies with `pip install -r requirements.txt`
   - Ensure you're using the correct Python environment

3. **No workspaces found**:
   - Check that your API key is correct
   - Ensure the account has at least one active workspace

4. **Time entries not visible**:
   - Verify the user ID is correct
   - Check that the specified period contains time entries
   - Ensure dates are in the correct format (YYYY-MM-DD)

### Tips

- Always use the `--show-entries` option before proceeding with the transfer to verify which entries will be transferred
- Start with a small date range (a few days) to test functionality before doing a massive transfer
- Create project and tag mappings if names don't exactly match between workspaces
- For large transfers, consider using the batch processing approach to avoid timeouts

### Getting Help

If you encounter issues not covered in this documentation:
1. Check the GitHub Issues page for similar problems
2. Run the script with verbose logging for more detailed error information
3. Submit a new issue with a detailed description of the problem, including error messages and steps to reproduce
