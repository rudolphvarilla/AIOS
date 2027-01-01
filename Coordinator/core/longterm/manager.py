"""
===========================================================
AIOS Long-Term Memory Manager
core/longterm/manager.py
===========================================================

Primary interface for Long-Term Memory.

Responsibilities
- Create, store, load, and delete memories.
- Keep storage implementation behind the manager boundary.

Coordinator should never access storage directly.

Version 1.1
===========================================================
"""

from uuid import uuid4

from core.longterm.models import (
    MemoryEntry,
    MemoryCategory,
    ImportanceLevel,
    current_timestamp,
)
from core.longterm.storage import LongTermStorage


class LongTermMemoryManager:

    def __init__(self, storage=None):
        """Accept an injected storage backend; default to the normal application store."""
        self.storage = storage if storage is not None else LongTermStorage()

    def create(
        self,
        title,
        summary,
        category=MemoryCategory.GENERAL,
        importance=ImportanceLevel.MEDIUM,
        keywords=None,
        source="USER",
    ):
        """Create an unsaved memory entry with normalized optional keyword input."""
        if keywords is None:
            keywords = []

        return MemoryEntry(
            id=self.generate_id(),
            timestamp=current_timestamp(),
            title=title,
            summary=summary,
            category=category,
            importance=importance,
            keywords=keywords,
            source=source,
        )

    def save(self, memory):
        """Persist one memory through the configured storage backend."""
        self.storage.append(memory)

    def load_all(self):
        """Return every memory currently held by the configured storage backend."""
        return self.storage.load()

    def delete(self, memory_id):
        """Delete a memory by ID through the configured backend; return its deletion status."""
        return self.storage.delete(memory_id)

    def update(self, memory):
        """Update an existing memory through the configured backend without changing its ID."""
        return self.storage.update(memory)

    def generate_id(self):
        """Generate a compact unique identifier for a new memory entry."""
        return f"mem_{uuid4().hex[:8]}"
