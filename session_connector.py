#!/usr/bin/env python3
"""
Session Connector - Cross-Session Memory Persistence for AI Agents

This script provides a universal way to persist and restore memory across sessions
for any AI agent system (Claude Code, custom agents, etc.).

Features:
- Universal memory format (JSON + Markdown index)
- Works with any agent that can read/write files
- Automatic memory loading on session start
- Memory synchronization across sessions
- Git-friendly format for version control
"""

import argparse
import json
import os
import sys
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# Use UTC alias if available (Python 3.11+), otherwise use timezone.utc
try:
    from datetime import UTC  # Python 3.11+
except ImportError:
    UTC = timezone.utc  # noqa: UP017


@dataclass
class Memory:
    """Represents a single memory entry."""

    name: str
    description: str
    content: str
    memory_type: str  # user, feedback, project, reference
    created_at: str
    updated_at: str
    metadata: dict[str, Any]
    tags: list[str]

    @classmethod
    def create(
        cls,
        name: str,
        description: str,
        content: str,
        memory_type: str = "project",
        tags: list[str] | None = None,
        metadata: dict[str, Any] | None = None,
    ) -> "Memory":
        """Create a new memory entry."""
        now = datetime.now(UTC).isoformat().replace("+00:00", "Z")
        return cls(
            name=name,
            description=description,
            content=content,
            memory_type=memory_type,
            created_at=now,
            updated_at=now,
            metadata=metadata or {},
            tags=tags or [],
        )

    def to_markdown(self) -> str:
        """Convert memory to markdown format with frontmatter."""
        frontmatter = {
            "name": self.name,
            "description": self.description,
            "metadata": {"type": self.memory_type, **self.metadata},
        }
        if self.tags:
            frontmatter["tags"] = self.tags

        fm_lines = ["---"]
        for key, value in frontmatter.items():
            if isinstance(value, dict):
                fm_lines.append(f"{key}:")
                for k, v in value.items():
                    fm_lines.append(f"  {k}: {v}")
            elif isinstance(value, list):
                fm_lines.append(f"{key}: {json.dumps(value)}")
            else:
                fm_lines.append(f"{key}: {value}")
        fm_lines.append("---")
        fm_lines.append("")
        fm_lines.append(self.content)
        return "\n".join(fm_lines)

    @classmethod
    def from_markdown(cls, markdown: str) -> "Memory":
        """Parse memory from markdown format."""
        lines = markdown.strip().split("\n")
        if not lines or lines[0] != "---":
            raise ValueError("Invalid memory format: missing frontmatter")

        # Find end of frontmatter
        end_idx = -1
        for i, line in enumerate(lines[1:], 1):
            if line == "---":
                end_idx = i
                break

        if end_idx == -1:
            raise ValueError("Invalid memory format: unclosed frontmatter")

        # Parse frontmatter
        fm_text = "\n".join(lines[1:end_idx])
        # Simple YAML-like parsing with proper nested dict support
        frontmatter = {}
        stack = [(frontmatter, -1)]  # (dict, indent_level)

        for line in fm_text.split("\n"):
            if not line.strip():
                continue

            # Calculate indent level
            indent = len(line) - len(line.lstrip())
            stripped = line.strip()

            # Pop stack until we find the right parent level
            while stack and stack[-1][1] >= indent:
                stack.pop()

            current_dict, _ = stack[-1]

            if stripped.endswith(":"):
                # This is a key that starts a nested dict
                key = stripped[:-1]
                current_dict[key] = {}
                stack.append((current_dict[key], indent))
            elif ": " in stripped:
                key, value = stripped.split(": ", 1)
                current_dict[key] = value.strip('"')

        content = "\n".join(lines[end_idx + 1 :]).strip()

        default_time = datetime.now(UTC).isoformat().replace("+00:00", "Z")
        return cls(
            name=frontmatter.get("name", ""),
            description=frontmatter.get("description", ""),
            content=content,
            memory_type=frontmatter.get("metadata", {}).get("type", "project"),
            created_at=frontmatter.get("created_at", default_time),
            updated_at=frontmatter.get("updated_at", default_time),
            metadata=frontmatter.get("metadata", {}),
            tags=(
                json.loads(frontmatter.get("tags", "[]"))
                if "tags" in frontmatter
                else []
            ),
        )


class SessionConnector:
    """Manages cross-session memory persistence."""

    def __init__(self, memory_dir: str | None = None, index_file: str = "MEMORY.md"):
        """
        Initialize the session connector.

        Args:
            memory_dir: Directory to store memory files (default: ~/.claude/memory)
            index_file: Name of the index file (default: MEMORY.md)
        """
        if memory_dir is None:
            memory_dir = os.path.join(os.path.expanduser("~"), ".claude", "memory")

        self.memory_dir = Path(memory_dir)
        self.memory_dir.mkdir(parents=True, exist_ok=True)
        self.index_file = self.memory_dir / index_file
        self.memories: dict[str, Memory] = {}

        # Create index file if it doesn't exist
        if not self.index_file.exists():
            self.index_file.write_text(
                "# Memory Index\n\nAuto-generated index of all memories.\n\n",
                encoding="utf-8",
            )

    def load_index(self) -> list[Memory]:
        """Load all memories from the index file."""
        if not self.index_file.exists():
            return []

        content = self.index_file.read_text(encoding="utf-8")
        # Parse index entries (each line: - [Title](file.md) — hook)
        memories = []
        for line in content.split("\n"):
            line = line.strip()
            if line.startswith("- [") and "](" in line and ")" in line:
                # Extract title and filename
                title_start = line.find("[") + 1
                title_end = line.find("](")
                line[title_start:title_end]

                file_start = line.find("](") + 2
                file_end = line.find(")")
                filename = line[file_start:file_end]

                if "—" in line:
                    line.split("—", 1)[1].strip()

                # Load the actual memory file
                mem_file = self.memory_dir / filename
                if mem_file.exists():
                    try:
                        mem_content = mem_file.read_text(encoding="utf-8")
                        memory = Memory.from_markdown(mem_content)
                        memories.append(memory)
                        self.memories[memory.name] = memory
                    except (OSError, ValueError, json.JSONDecodeError) as e:
                        print(
                            f"Warning: Failed to load memory {filename}: {e}",
                            file=sys.stderr,
                        )

        return memories

    def save_memory(self, memory: Memory) -> Path:
        """Save a memory to disk and update index."""
        # Sanitize filename
        safe_name = "".join(c for c in memory.name if c.isalnum() or c in "-_").lower()
        if not safe_name:
            safe_name = "memory"
        filename = f"{safe_name}.md"
        filepath = self.memory_dir / filename

        # Write memory file
        filepath.write_text(memory.to_markdown(), encoding="utf-8")

        # Update in-memory index
        self.memories[memory.name] = memory

        # Update index file
        self._update_index()

        return filepath

    def _update_index(self):
        """Update the MEMORY.md index file."""
        lines = ["# Memory Index", "", "Auto-generated index of all memories.", ""]

        for memory in sorted(
            self.memories.values(), key=lambda m: m.updated_at, reverse=True
        ):
            safe_name = "".join(
                c for c in memory.name if c.isalnum() or c in "-_"
            ).lower()
            filename = f"{safe_name}.md"
            lines.append(f"- [{memory.description}]({filename}) — {memory.memory_type}")

        self.index_file.write_text("\n".join(lines), encoding="utf-8")

    def get_memory(self, name: str) -> Memory | None:
        """Get a memory by name."""
        if name in self.memories:
            return self.memories[name]

        # Try loading from file
        safe_name = "".join(c for c in name if c.isalnum() or c in "-_").lower()
        filepath = self.memory_dir / f"{safe_name}.md"
        if filepath.exists():
            memory = Memory.from_markdown(filepath.read_text(encoding="utf-8"))
            self.memories[name] = memory
            return memory

        return None

    def list_memories(self, memory_type: str | None = None) -> list[Memory]:
        """List all memories, optionally filtered by type."""
        memories = list(self.memories.values())
        if memory_type:
            memories = [m for m in memories if m.memory_type == memory_type]
        return sorted(memories, key=lambda m: m.updated_at, reverse=True)

    def delete_memory(self, name: str) -> bool:
        """Delete a memory by name."""
        if name not in self.memories:
            return False

        memory = self.memories[name]
        safe_name = "".join(c for c in memory.name if c.isalnum() or c in "-_").lower()
        filepath = self.memory_dir / f"{safe_name}.md"

        if filepath.exists():
            filepath.unlink()

        del self.memories[name]
        self._update_index()
        return True

    def search_memories(self, query: str) -> list[Memory]:
        """Search memories by content, description, or tags."""
        query = query.lower()
        results = []
        for memory in self.memories.values():
            if (
                query in memory.content.lower()
                or query in memory.description.lower()
                or query in memory.name.lower()
                or any(query in tag.lower() for tag in memory.tags)
            ):
                results.append(memory)
        return sorted(results, key=lambda m: m.updated_at, reverse=True)

    def export_to_json(self, output_path: str):
        """Export all memories to a JSON file."""
        data = {
            "exported_at": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
            "memory_count": len(self.memories),
            "memories": [asdict(m) for m in self.memories.values()],
        }
        Path(output_path).write_text(json.dumps(data, indent=2), encoding="utf-8")

    def import_from_json(self, input_path: str) -> int:
        """Import memories from a JSON file."""
        data = json.loads(Path(input_path).read_text(encoding="utf-8"))
        count = 0
        for mem_data in data.get("memories", []):
            memory = Memory(**mem_data)
            self.save_memory(memory)
            count += 1
        return count

    def sync_with_git(
        self, repo_path: str | None = None, commit_message: str | None = None
    ) -> bool:
        """Sync memory directory with a Git repository."""
        if repo_path is None:
            repo_path = str(self.memory_dir)

        repo = Path(repo_path)
        if not (repo / ".git").exists():
            print(f"No git repository found at {repo}", file=sys.stderr)
            return False

        try:
            import subprocess

            # Add all memory files
            subprocess.run(
                ["git", "add", "."], cwd=repo, check=True, capture_output=True
            )

            # Check if there are changes
            result = subprocess.run(
                ["git", "status", "--porcelain"],
                cwd=repo,
                check=True,
                capture_output=True,
                text=True,
            )

            if not result.stdout.strip():
                print("No changes to commit")
                return True

            # Commit
            msg = (
                commit_message
                or f"Update memories - {datetime.now(UTC).isoformat().replace('+00:00', 'Z')}"
            )
            subprocess.run(
                ["git", "commit", "-m", msg], cwd=repo, check=True, capture_output=True
            )

            # Push
            subprocess.run(["git", "push"], cwd=repo, check=True, capture_output=True)

            print("Successfully synced memories to git repository")
            return True
        except subprocess.CalledProcessError as e:
            print(f"Git sync failed: {e.stderr}", file=sys.stderr)
            return False
        except FileNotFoundError:
            print("Git not found in PATH", file=sys.stderr)
            return False


def create_sample_memories(connector: SessionConnector) -> list[Memory]:
    """Create sample memories for demonstration."""
    samples = [
        Memory.create(
            name="project-setup",
            description="Initial project configuration and dependencies",
            content="""# Project Setup

This project uses a universal memory format that works across AI agent sessions.

## Dependencies
- Python 3.8+
- Git (for sync)

## Configuration
Set MEMORY_DIR environment variable to customize storage location.
Default: ~/.claude/memory""",
            memory_type="project",
            tags=["setup", "configuration"],
        ),
        Memory.create(
            name="user-preferences",
            description="User preferences for AI agent behavior",
            content="""# User Preferences

## Communication Style
- Concise, technical responses
- Show code examples when relevant
- Prefer markdown formatting

## Tool Preferences
- Use bash for system commands
- Use Python for data processing
- Auto-save memories after each interaction""",
            memory_type="user",
            tags=["preferences", "behavior"],
        ),
        Memory.create(
            name="session-workflow",
            description="Standard workflow for starting new sessions",
            content="""# Session Workflow

## On Session Start
1. Load memories from memory directory
2. Display relevant memories based on context
3. Continue from last checkpoint if available

## During Session
1. Create memories for important decisions
2. Update existing memories as needed
3. Tag memories for easy retrieval

## On Session End
1. Save all new/updated memories
2. Sync with git repository
3. Create checkpoint for next session""",
            memory_type="project",
            tags=["workflow", "process"],
        ),
    ]

    for memory in samples:
        connector.save_memory(memory)

    return samples


def main():
    parser = argparse.ArgumentParser(
        description="Session Connector - Cross-session memory persistence for AI agents"
    )
    parser.add_argument(
        "--memory-dir",
        default=None,
        help="Memory directory (default: ~/.claude/memory)",
    )
    parser.add_argument(
        "--init",
        action="store_true",
        help="Initialize memory directory with sample memories",
    )
    parser.add_argument("--list", action="store_true", help="List all memories")
    parser.add_argument(
        "--type",
        choices=["user", "feedback", "project", "reference"],
        help="Filter memories by type",
    )
    parser.add_argument("--get", help="Get a specific memory by name")
    parser.add_argument("--search", help="Search memories by query")
    parser.add_argument(
        "--create",
        nargs=3,
        metavar=("NAME", "DESCRIPTION", "CONTENT"),
        help="Create a new memory (name, description, content)",
    )
    parser.add_argument("--delete", help="Delete a memory by name")
    parser.add_argument("--export", help="Export memories to JSON file")
    parser.add_argument(
        "--import", dest="import_file", help="Import memories from JSON file"
    )
    parser.add_argument("--sync", action="store_true", help="Sync with git repository")
    parser.add_argument("--repo", help="Git repository path for sync")

    args = parser.parse_args()

    connector = SessionConnector(args.memory_dir)
    connector.load_index()

    if args.init:
        print("Initializing memory directory with sample memories...")
        create_sample_memories(connector)
        print(f"Created sample memories in {connector.memory_dir}")
        return

    if args.list:
        memories = connector.list_memories(args.type)
        if not memories:
            print("No memories found.")
            return
        for mem in memories:
            print(f"  [{mem.memory_type}] {mem.name}: {mem.description}")
        return

    if args.get:
        memory = connector.get_memory(args.get)
        if memory:
            print(memory.to_markdown())
        else:
            print(f"Memory '{args.get}' not found", file=sys.stderr)
            sys.exit(1)
        return

    if args.search:
        results = connector.search_memories(args.search)
        if not results:
            print("No matching memories found.")
            return
        for mem in results:
            print(f"  [{mem.memory_type}] {mem.name}: {mem.description}")
        return

    if args.create:
        name, desc, content = args.create
        memory = Memory.create(name, desc, content)
        connector.save_memory(memory)
        print(f"Created memory: {name}")
        return

    if args.delete:
        if connector.delete_memory(args.delete):
            print(f"Deleted memory: {args.delete}")
        else:
            print(f"Memory '{args.delete}' not found", file=sys.stderr)
            sys.exit(1)
        return

    if args.export:
        connector.export_to_json(args.export)
        print(f"Exported {len(connector.memories)} memories to {args.export}")
        return

    if args.import_file:
        count = connector.import_from_json(args.import_file)
        print(f"Imported {count} memories from {args.import_file}")
        return

    if args.sync:
        if connector.sync_with_git(args.repo):
            print("Sync completed successfully")
        else:
            print("Sync failed", file=sys.stderr)
            sys.exit(1)
        return

    # Default: show help
    parser.print_help()


if __name__ == "__main__":
    main()
