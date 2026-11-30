# Session Connector - Cross-Session Memory Persistence for AI Agents

A universal, agent-agnostic memory persistence system that works across sessions and can be shared via Git. Compatible with **Claude Code**, custom AI agents, and any system that can read/write files.

[![Agensi](https://img.shields.io/badge/Agensi.io-Available-brightgreen?style=for-the-badge&logo=data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSIyNCIgaGVpZ2h0PSIyNCIgdmlld0JveD0iMCAwIDI0IDI0Ij48cGF0aCBkPSJNMTIgMkM2LjQ4IDIgMiA2LjQ4IDIgMTJzNC40OCAxMCAxMCAxMCAxMC00LjQ4IDEwLTEwUzE3LjUyIDIgMTIgMnptMCAxOGMtNC40MSAwLTgtMy41OS04LThzMy41OS04IDgtOCA4IDMuNTkgOCA4LTMuNTkgOC04IDh6bS0xLTEzaC0yVjZoMnYzSGg4di0zaC0ydjloLTJ6bTQgMTh2LTloMlY2aDJsLTQgNWg0eiIvPjwvc3ZnPg==)](https://www.agensi.io/r/BENINBISMARK)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Tests](https://img.shields.io/badge/tests-15%20passing-brightgreen.svg)]()

> **🎉 Available on Agensi.io** — [Get Session Connector](https://www.agensi.io/r/BENINBISMARK) (affiliate link — you earn 20% of their first 6 months of purchases)

## 🎯 What It Does

- **Persists memories** across AI agent sessions (Claude Code, custom agents, etc.)
- **Universal format** - Markdown files with YAML frontmatter + JSON export
- **Git-native** - Version control your memories, share across machines/team
- **Agent-agnostic** - Works with any AI agent that can read/write files
- **Search & filter** - Find memories by content, tags, type, or description
- **Auto-indexing** - Maintains a `MEMORY.md` index for quick overview

## 📦 Quick Start

### 1. Clone & Install
```bash
git clone https://github.com/Benin-Bismark/Session-connector-.git
cd Session-connector-
pip install -r requirements.txt
# Or install as package: pip install -e .
```

### 2. Initialize Memory Store
```bash
# Initialize with sample memories in default location (~/.claude/memory)
python session_connector.py --init

# Or specify custom directory
python session_connector.py --init --memory-dir ./my-memories
```

### 3. Use with Claude Code (or any agent)

**For Claude Code** - Add to your project's `CLAUDE.md` or settings:

```markdown
# Memory Configuration
MEMORY_DIR: ~/.claude/memory

# On session start, Claude Code will:
# 1. Load memories from MEMORY_DIR
# 2. Display relevant memories based on context
# 3. Continue from last checkpoint
```

**For any agent** - Just read/write the memory files:
```python
from session_connector import SessionConnector, Memory

connector = SessionConnector("~/.claude/memory")
connector.load_index()

# Create a memory
memory = Memory.create(
    name="my-decision",
    description="Chose PostgreSQL over MongoDB",
    content="Decided on PostgreSQL for ACID compliance and relational data needs.",
    memory_type="project",
    tags=["architecture", "database"]
)
connector.save_memory(memory)

# Search memories
results = connector.search_memories("database")
```

### 4. Sync with Git (Share Across Sessions/Machines)
```bash
# Initialize git in memory directory (one-time)
cd ~/.claude/memory
git init
git remote add origin https://github.com/Benin-Bismark/Session-connector-.git
git pull origin main

# Sync memories
python session_connector.py --sync --repo ~/.claude/memory
```

## 🛠️ CLI Usage

```bash
# Initialize with samples
python session_connector.py --init

# List all memories
python session_connector.py --list

# List only project memories
python session_connector.py --list --type project

# Get a specific memory
python session_connector.py --get project-setup

# Search memories
python session_connector.py --search "database"

# Create a new memory
python session_connector.py --create "api-design" "REST API design decisions" "Chose REST over GraphQL for simplicity..."

# Delete a memory
python session_connector.py --delete old-memory

# Export to JSON (backup/share)
python session_connector.py --export memories-backup.json

# Import from JSON
python session_connector.py --import memories-backup.json

# Sync with git repository
python session_connector.py --sync --repo ~/.claude/memory
```

## 📁 Memory Format

Each memory is a Markdown file with YAML frontmatter:

```markdown
---
name: "project-setup"
description: "Initial project configuration and dependencies"
metadata:
  type: "project"  # user, feedback, project, reference
  custom_field: "value"
tags: ["setup", "configuration"]
created_at: "2026-11-29T12:34:56.789Z"
updated_at: "2026-11-29T12:34:56.789Z"
---

# Project Setup

This project uses a universal memory format that works across AI agent sessions.

## Dependencies
- Python 3.8+
- Git (for sync)
```

The index file (`MEMORY.md`) maintains a table of contents:
```markdown
# Memory Index

Auto-generated index of all memories.

- [Initial project configuration and dependencies](project-setup.md) — project
- [User preferences for AI agent behavior](user-preferences.md) — user
- [Standard workflow for starting new sessions](session-workflow.md) — project
```

## 🔧 Integration Examples

### Claude Code (Automatic Loading)
Add to your `~/.claude/settings.json`:
```json
{
  "hooks": {
    "SessionStart": [
      {
        "matcher": ".*",
        "hooks": [
          {
            "type": "command",
            "command": "python /path/to/session_connector.py --list"
          }
        ]
      }
    ]
  }
}
```

### Custom Python Agent
```python
# agent_memory.py
from session_connector import SessionConnector, Memory

class AgentWithMemory:
    def __init__(self, memory_dir="~/.claude/memory"):
        self.connector = SessionConnector(memory_dir)
        self.connector.load_index()
    
    def remember(self, name, description, content, memory_type="project", tags=None):
        memory = Memory.create(name, description, content, memory_type, tags)
        self.connector.save_memory(memory)
    
    def recall(self, query):
        return self.connector.search_memories(query)
    
    def get_context(self):
        """Get all memories for context injection"""
        return self.connector.list_memories()
```

### Shell/Bash Integration
```bash
# Add to ~/.bashrc or ~/.zshrc
alias remember='python /path/to/session_connector.py --create'
alias recall='python /path/to/session_connector.py --search'
alias memories='python /path/to/session_connector.py --list'

# Usage
remember "meeting-notes" "Team standup 2026-11-29" "Discussed sprint priorities..."
recall "standup"
memories
```

## 🔄 Git Sync Workflow

### First Time Setup
```bash
# 1. Initialize memory directory as git repo
cd ~/.claude/memory
git init
git remote add origin https://github.com/Benin-Bismark/Session-connector-.git

# 2. Pull existing memories (if any)
git pull origin main --allow-unrelated-histories

# 3. Initialize with samples
python /path/to/session_connector.py --init

# 4. Push to GitHub
python /path/to/session_connector.py --sync
```

### Daily Workflow
```bash
# Start of session - pull latest
cd ~/.claude/memory && git pull

# ... work with memories ...

# End of session - push changes
python /path/to/session_connector.py --sync
```

### Automated Sync (Cron/Git Hooks)
```bash
# Add to crontab for hourly sync
0 * * * * cd ~/.claude/memory && git pull && python /path/to/session_connector.py --sync
```

## 📋 Memory Types

| Type | Use Case | Examples |
|------|----------|----------|
| `user` | User preferences, behavior | Communication style, tool preferences |
| `project` | Project-specific knowledge | Architecture decisions, setup docs |
| `feedback` | Corrections, improvements | "User prefers concise responses" |
| `reference` | External resources, links | API docs, tutorials, papers |

## 🧪 Testing

```bash
# Run tests
python -m pytest tests/ -v

# Test CLI
python session_connector.py --init --memory-dir /tmp/test-memory
python session_connector.py --list --memory-dir /tmp/test-memory
python session_connector.py --search "setup" --memory-dir /tmp/test-memory
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

MIT License - feel free to use in any project!

## 🙏 Acknowledgments

- Inspired by Claude Code's memory system
- Built for the AI agent community
- Designed to be agent-agnostic and portable

## 🔗 Get Session Connector

**Available on Agensi.io** — [Get Session Connector](https://www.agensi.io/r/BENINBISMARK) (affiliate link — you earn 20% of their first 6 months of purchases)

Your purchase supports continued development of open-source AI agent tooling.
