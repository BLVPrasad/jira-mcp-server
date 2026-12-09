# Jira MCP Server (Claude Code)

## Setup

1. Create virtual environment:
   python -m venv venv
   source venv/bin/activate  (Windows: venv\Scripts\activate)

2. Install dependencies:
   pip install -r requirements.txt

3. Update .env file with Jira credentials

4. Run server:
   python server.py

## VS Code Setup

Create .vscode/mcp.json:

{
  "servers": {
    "jira": {
      "command": "python",
      "args": ["server.py"]
    }
  }
}

## Usage

Inside Claude Code:

- Create Jira ticket
- Update Jira ticket
- Add comments


# Jira MCP Server

A Model Context Protocol (MCP) server that integrates Atlassian Jira with Claude AI, enabling seamless project management automation through conversational AI.

## Table of Contents

- [Overview](#overview)
- [What is MCP?](#what-is-mcp)
- [Features](#features)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Environment Variables](#environment-variables)
- [Running the Server](#running-the-server)
- [VS Code Integration](#vs-code-integration)
- [Available Tools](#available-tools)
- [Usage Examples](#usage-examples)
- [Troubleshooting](#troubleshooting)

## Overview

The Jira MCP Server is a Python-based application that implements the Model Context Protocol to bridge Atlassian Jira and Claude AI. It enables developers and teams to automate Jira workflows directly from Claude conversations, streamlining issue management, ticket creation, updates, comments, and status transitions without leaving the chat interface.

### Use Cases

- **Automated Issue Management**: Create and manage Jira tickets through conversational AI
- **Workflow Automation**: Transition issues between statuses programmatically
- **Documentation**: Add comments and updates to tickets during development discussions
- **Integration**: Embed Jira operations into Claude-powered workflows and agents
- **Team Collaboration**: Enable team members to interact with Jira through an AI assistant

## What is MCP?

The **Model Context Protocol** (MCP) is an open protocol that enables standardized connections between LLMs (Large Language Models) and various tools/services. It allows Claude to:

- Access external tools and APIs safely
- Execute operations in external systems
- Maintain context across multiple tool interactions
- Operate with proper authentication and error handling

This server implements the MCP specification, exposing Jira operations as tools that Claude can invoke autonomously.

## Features

### Core Capabilities

- **Create Issues**: Generate new Jira tickets with summary, description, and issue type
- **Update Issues**: Modify existing issue summaries
- **Add Comments**: Post comments on issues for discussion and documentation
- **Move Issues**: Transition issues between workflow statuses (To Do, In Progress, Done, etc.)
- **Status Management**: Automatically retrieve and apply available transitions for each project

### Technical Features

- RESTful API integration using Jira's official API endpoints
- Secure authentication using email and API tokens
- Error handling and validation
- Support for multiple issue types
- Rich document formatting for descriptions and comments

## Prerequisites

### System Requirements

- Python 3.8 or higher
- pip (Python package manager)
- Virtual environment support (venv or virtualenv)

### Jira Requirements

- Active Atlassian Jira instance (Cloud or Server)
- Administrator or user account with API access
- API token (generated from account settings)
- Project key for the target Jira project

### VS Code Requirements

- Visual Studio Code with Claude extension
- MCP server support enabled in Claude

## Installation

### 1. Clone or Download the Repository

```bash
cd /path/to/jira-mcp-server
```

### 2. Create and Activate Virtual Environment

**On Linux/macOS:**
```bash
python -m venv venv
source venv/bin/activate
```

**On Windows (PowerShell):**
```bash
python -m venv venv
venv\Scripts\Activate.ps1
```

**On Windows (Command Prompt):**
```bash
python -m venv venv
venv\Scripts\activate.bat
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- **fastmcp**: The Model Context Protocol server framework
- **requests**: HTTP library for API calls
- **python-dotenv**: Environment variable management

## Configuration

### Create .env File

Create a `.env` file in the project root directory with your Jira credentials:

```bash
JIRA_BASE=https://your-domain.atlassian.net
JIRA_EMAIL=your-email@example.com
JIRA_API_TOKEN=your-api-token-here
JIRA_PROJECT_KEY=PROJ
```

### Environment Variables Explained

| Variable | Description | Example |
|----------|-------------|---------|
| `JIRA_BASE` | Base URL of your Jira instance | `https://mycompany.atlassian.net` |
| `JIRA_EMAIL` | Email associated with Jira account | `developer@company.com` |
| `JIRA_API_TOKEN` | API token for authentication | Generated from Jira settings |
| `JIRA_PROJECT_KEY` | Key identifier for your project | `DEV`, `PROJ`, `TASK` |

### Obtaining Your API Token

1. Go to https://id.atlassian.com/manage/api-tokens
2. Click **Create API token**
3. Give it a descriptive name
4. Copy the token and add it to your `.env` file
5. **Note**: Tokens can only be viewed once after creation

## Running the Server

### Direct Execution

```bash
python server.py
```

The server will start and listen for MCP protocol messages.

### With Environment Variables

```bash
# Linux/macOS
export $(cat .env | xargs) && python server.py

# Windows PowerShell
$env:JIRA_BASE='https://your-domain.atlassian.net'; python server.py
```

## VS Code Integration

### Setup MCP Configuration

Create (or update) `.vscode/mcp.json` in your workspace:

```json
{
  "servers": {
    "jira": {
      "command": "python",
      "args": ["server.py"],
      "env": {
        "JIRA_BASE": "https://your-domain.atlassian.net",
        "JIRA_EMAIL": "your-email@example.com",
        "JIRA_API_TOKEN": "your-api-token",
        "JIRA_PROJECT_KEY": "PROJ"
      }
    }
  }
}
```

Alternatively, reference environment variables from `.env`:

```json
{
  "servers": {
    "jira": {
      "command": "python",
      "args": [
        "-c",
        "from dotenv import load_dotenv; load_dotenv(); import server"
      ]
    }
  }
}
```

### Activate in Claude

1. Open VS Code Command Palette (Ctrl+Shift+P / Cmd+Shift+P)
2. Search for "MCP" or "Claude"
3. Add/enable the Jira server
4. Restart Claude chat if needed

## Available Tools

### 1. create_issue

Creates a new Jira issue in the configured project.

**Parameters:**
- `summary` (string, required): Brief title/subject of the issue
- `description` (string, required): Detailed description of the issue
- `issue_type` (string, optional): Type of issue (default: "Task")
  - Common types: Task, Bug, Story, Sub-task, Epic

**Returns:**
- Full issue object with key, ID, and other metadata

**Example:**
```python
create_issue(
    summary="Implement user authentication",
    description="Add OAuth2 authentication to the web application",
    issue_type="Task"
)
```

### 2. update_issue

Updates the summary of an existing Jira issue.

**Parameters:**
- `issue_key` (string, required): Issue identifier (e.g., "PROJ-123")
- `summary` (string, required): New summary text

**Returns:**
- Status confirmation object

**Example:**
```python
update_issue("PROJ-123", "Updated: Implement user authentication with OAuth2")
```

### 3. add_comment

Adds a comment to an existing Jira issue.

**Parameters:**
- `issue_key` (string, required): Issue identifier
- `comment` (string, required): Comment text to add

**Returns:**
- Status confirmation with comment added

**Example:**
```python
add_comment("PROJ-123", "Started implementation. Will use Auth0 for OAuth provider.")
```

### 4. move_issue

Transitions an issue to a different workflow status.

**Parameters:**
- `issue_key` (string, required): Issue identifier
- `status` (string, required): Target status name

**Returns:**
- Status confirmation or error if transition invalid

**Example:**
```python
move_issue("PROJ-123", "In Progress")
```

**Valid statuses depend on your Jira workflow**, typically including:
- To Do
- In Progress
- In Review
- Done

## Usage Examples

### Example 1: Create and Update a Bug Report

```
User: I found a critical bug in the login page. Create a Jira ticket for it.

Claude will call:
create_issue(
    summary="Critical: Login page fails on Firefox",
    description="Users cannot log in when using Firefox browser. Error occurs after password entry.",
    issue_type="Bug"
)
→ Creates PROJ-456

Claude: Then update it:
add_comment("PROJ-456", "Reproduced on Firefox 120.0. Works on Chrome. Likely browser compatibility issue.")
move_issue("PROJ-456", "In Progress")
```

### Example 2: Batch Issue Creation

```
User: Create issues for the following tasks:
1. Update documentation
2. Refactor database layer
3. Add unit tests

Claude will call create_issue three times:
- create_issue("Update documentation", "Update API docs and README files", "Task")
- create_issue("Refactor database layer", "Improve query performance and code structure", "Task")
- create_issue("Add unit tests", "Increase test coverage to 80%", "Task")
→ Creates PROJ-457, PROJ-458, PROJ-459
```

### Example 3: Workflow Automation

```
User: Move all development tasks to In Progress for the sprint.

Claude will call:
move_issue("PROJ-100", "In Progress")
move_issue("PROJ-101", "In Progress")
move_issue("PROJ-102", "In Progress")
...
```

## Troubleshooting

### Connection Issues

**Problem**: `Connection refused` or `timeout`
- **Solution**: Verify `JIRA_BASE` URL is correct and accessible
- Check network connectivity
- Ensure Jira instance is running and not in maintenance mode

### Authentication Errors

**Problem**: `401 Unauthorized`
- **Solution**: 
  - Verify email and API token are correct
  - Regenerate API token if it's expired
  - Ensure token hasn't been revoked in Jira settings
  - Check `.env` file has correct credentials

### Status Transition Not Found

**Problem**: `Status 'Status Name' not found`
- **Solution**:
  - Check available statuses in your Jira workflow
  - Use exact status name (case may matter)
  - Verify the transition is allowed from current status
  - Some statuses may require additional checks (e.g., linked issues)

### Issue Not Found

**Problem**: `Error in add_comment` for non-existent issue
- **Solution**:
  - Verify issue key is correct format (e.g., `PROJ-123`)
  - Check issue exists in your Jira instance
  - Ensure user has permission to access the issue

### MCP Server Won't Start

**Problem**: `ModuleNotFoundError` or import errors
- **Solution**:
  - Ensure virtual environment is activated
  - Reinstall dependencies: `pip install -r requirements.txt`
  - Check Python version (3.8+)
  - Verify `.env` file exists in project root

### Claude Can't Find Tools

**Problem**: Tools not available in Claude
- **Solution**:
  - Restart Claude completely
  - Verify `.vscode/mcp.json` is properly formatted
  - Check MCP server is running without errors
  - Look for error messages in server logs

## API Documentation

For detailed Jira REST API documentation, visit:
- https://developer.atlassian.com/cloud/jira/rest/v3/

## Support & Contribution

For issues or feature requests, please check:
- Jira project documentation
- Official Atlassian Jira API docs
- MCP specification at https://modelcontextprotocol.io/

## License

This project integrates with Atlassian Jira. Ensure compliance with Jira licensing terms.
