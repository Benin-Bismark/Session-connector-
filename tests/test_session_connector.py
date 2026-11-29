#!/usr/bin/env python3
"""
Tests for Session Connector
"""

import json
import os
import shutil

# Add parent directory to path
import sys
import tempfile
from pathlib import Path

import pytest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from session_connector import Memory, SessionConnector


class TestMemory:
    """Test Memory dataclass."""

    def test_create_memory(self):
        memory = Memory.create(
            name="test-memory",
            description="Test description",
            content="Test content",
            memory_type="project",
            tags=["tag1", "tag2"],
        )
        assert memory.name == "test-memory"
        assert memory.description == "Test description"
        assert memory.content == "Test content"
        assert memory.memory_type == "project"
        assert memory.tags == ["tag1", "tag2"]
        assert memory.created_at == memory.updated_at
        assert memory.created_at.endswith("Z")

    def test_memory_to_markdown(self):
        memory = Memory.create(
            name="test-memory",
            description="Test description",
            content="Test content",
            memory_type="user",
            tags=["tag1"],
        )
        markdown = memory.to_markdown()
        assert "---" in markdown
        assert "name: test-memory" in markdown
        assert "description: Test description" in markdown
        assert "type: user" in markdown
        assert "tag1" in markdown
        assert "Test content" in markdown

    def test_memory_from_markdown(self):
        markdown = """---
name: test-memory
description: Test description
metadata:
  type: project
  custom: value
tags: ["tag1", "tag2"]
created_at: "2026-01-01T00:00:00Z"
updated_at: "2026-01-01T00:00:00Z"
---
# Test Content

This is test content."""

        memory = Memory.from_markdown(markdown)
        assert memory.name == "test-memory"
        assert memory.description == "Test description"
        assert memory.memory_type == "project"
        assert memory.metadata.get("custom") == "value"
        assert memory.tags == ["tag1", "tag2"]
        assert memory.content == "# Test Content\n\nThis is test content."


class TestSessionConnector:
    """Test SessionConnector class."""

    @pytest.fixture
    def temp_dir(self):
        """Create a temporary directory for testing."""
        tmpdir = tempfile.mkdtemp()
        yield tmpdir
        shutil.rmtree(tmpdir)

    @pytest.fixture
    def connector(self, temp_dir):
        """Create a SessionConnector with temp directory."""
        return SessionConnector(temp_dir)

    def test_init_creates_directory(self, temp_dir):
        """Test that connector creates memory directory."""
        connector = SessionConnector(temp_dir)
        assert Path(temp_dir).exists()
        assert connector.index_file.exists()

    def test_save_and_load_memory(self, connector):
        """Test saving and loading a memory."""
        memory = Memory.create(
            name="test-memory",
            description="Test description",
            content="Test content",
            memory_type="project",
            tags=["test"],
        )
        filepath = connector.save_memory(memory)

        assert filepath.exists()
        assert filepath.name == "test-memory.md"

        # Load from connector
        loaded = connector.get_memory("test-memory")
        assert loaded is not None
        assert loaded.name == "test-memory"
        assert loaded.content == "Test content"

    def test_load_index(self, connector):
        """Test loading index from disk."""
        # Create some memories
        for i in range(3):
            memory = Memory.create(
                name=f"memory-{i}",
                description=f"Description {i}",
                content=f"Content {i}",
                memory_type="project",
            )
            connector.save_memory(memory)

        # Create new connector and load index
        new_connector = SessionConnector(connector.memory_dir)
        memories = new_connector.load_index()

        assert len(memories) == 3
        assert all(m.memory_type == "project" for m in memories)

    def test_list_memories(self, connector):
        """Test listing memories."""
        for i in range(3):
            memory = Memory.create(
                name=f"memory-{i}",
                description=f"Description {i}",
                content=f"Content {i}",
                memory_type="project" if i % 2 == 0 else "user",
            )
            connector.save_memory(memory)

        all_memories = connector.list_memories()
        assert len(all_memories) == 3

        project_memories = connector.list_memories("project")
        assert len(project_memories) == 2

        user_memories = connector.list_memories("user")
        assert len(user_memories) == 1

    def test_search_memories(self, connector):
        """Test searching memories."""
        memory1 = Memory.create(
            name="memory-1",
            description="Database configuration",
            content="PostgreSQL setup with connection pooling",
            memory_type="project",
            tags=["database", "postgresql"],
        )
        memory2 = Memory.create(
            name="memory-2",
            description="API design",
            content="REST API with JSON responses",
            memory_type="project",
            tags=["api", "rest"],
        )
        connector.save_memory(memory1)
        connector.save_memory(memory2)

        # Search by content
        results = connector.search_memories("postgresql")
        assert len(results) == 1
        assert results[0].name == "memory-1"

        # Search by tag
        results = connector.search_memories("api")
        assert len(results) == 1
        assert results[0].name == "memory-2"

        # Search by description
        results = connector.search_memories("database")
        assert len(results) == 1

    def test_delete_memory(self, connector):
        """Test deleting a memory."""
        memory = Memory.create(
            name="to-delete",
            description="Will be deleted",
            content="Delete me",
            memory_type="project",
        )
        connector.save_memory(memory)

        assert connector.get_memory("to-delete") is not None

        result = connector.delete_memory("to-delete")
        assert result is True

        assert connector.get_memory("to-delete") is None
        assert not (connector.memory_dir / "to-delete.md").exists()

    def test_export_import_json(self, connector, temp_dir):
        """Test exporting and importing JSON."""
        # Create memories
        for i in range(3):
            memory = Memory.create(
                name=f"memory-{i}",
                description=f"Description {i}",
                content=f"Content {i}",
                memory_type="project",
            )
            connector.save_memory(memory)

        # Export
        export_path = Path(temp_dir) / "export.json"
        connector.export_to_json(str(export_path))

        assert export_path.exists()

        # Verify export content
        with open(export_path) as f:
            data = json.load(f)
        assert data["memory_count"] == 3
        assert len(data["memories"]) == 3

        # Import to new connector
        new_connector = SessionConnector(Path(temp_dir) / "import-dir")
        count = new_connector.import_from_json(str(export_path))

        assert count == 3
        assert len(new_connector.list_memories()) == 3

    def test_update_index(self, connector):
        """Test that index file is updated."""
        memory = Memory.create(
            name="test-memory",
            description="Test description",
            content="Test content",
            memory_type="project",
        )
        connector.save_memory(memory)

        index_content = connector.index_file.read_text()
        assert "Test description" in index_content
        assert "test-memory.md" in index_content
        assert "project" in index_content


class TestCLI:
    """Test CLI functionality."""

    @pytest.fixture
    def temp_dir(self):
        tmpdir = tempfile.mkdtemp()
        yield tmpdir
        shutil.rmtree(tmpdir)

    def test_cli_init(self, temp_dir):
        """Test CLI init command."""
        import subprocess

        result = subprocess.run(
            [
                sys.executable,
                str(Path(__file__).parent.parent / "session_connector.py"),
                "--init",
                "--memory-dir",
                temp_dir,
            ],
            capture_output=True,
            text=True,
        )

        assert result.returncode == 0
        assert "Created sample memories" in result.stdout

        # Check memories were created - need to load index first
        connector = SessionConnector(temp_dir)
        connector.load_index()
        memories = connector.list_memories()
        assert len(memories) == 3

    def test_cli_list(self, temp_dir):
        """Test CLI list command."""
        import subprocess

        connector = SessionConnector(temp_dir)
        create_sample_memories(connector)

        result = subprocess.run(
            [
                sys.executable,
                str(Path(__file__).parent.parent / "session_connector.py"),
                "--list",
                "--memory-dir",
                temp_dir,
            ],
            capture_output=True,
            text=True,
        )

        assert result.returncode == 0
        assert "project-setup" in result.stdout
        assert "user-preferences" in result.stdout

    def test_cli_get(self, temp_dir):
        """Test CLI get command."""
        import subprocess

        connector = SessionConnector(temp_dir)
        create_sample_memories(connector)

        result = subprocess.run(
            [
                sys.executable,
                str(Path(__file__).parent.parent / "session_connector.py"),
                "--get",
                "project-setup",
                "--memory-dir",
                temp_dir,
            ],
            capture_output=True,
            text=True,
        )

        assert result.returncode == 0
        assert "Project setup content" in result.stdout
        assert "dependencies" in result.stdout

    def test_cli_search(self, temp_dir):
        """Test CLI search command."""
        import subprocess

        connector = SessionConnector(temp_dir)
        create_sample_memories(connector)

        result = subprocess.run(
            [
                sys.executable,
                str(Path(__file__).parent.parent / "session_connector.py"),
                "--search",
                "setup",
                "--memory-dir",
                temp_dir,
            ],
            capture_output=True,
            text=True,
        )

        assert result.returncode == 0
        assert "project-setup" in result.stdout


def create_sample_memories(connector: SessionConnector):
    """Helper to create sample memories."""
    samples = [
        Memory.create(
            name="project-setup",
            description="Initial project configuration and dependencies",
            content="Project setup content",
            memory_type="project",
            tags=["setup"],
        ),
        Memory.create(
            name="user-preferences",
            description="User preferences for AI agent behavior",
            content="User preferences content",
            memory_type="user",
            tags=["preferences"],
        ),
        Memory.create(
            name="session-workflow",
            description="Standard workflow for starting new sessions",
            content="Workflow content",
            memory_type="project",
            tags=["workflow"],
        ),
    ]
    for memory in samples:
        connector.save_memory(memory)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
