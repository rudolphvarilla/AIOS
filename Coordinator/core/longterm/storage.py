"""
===========================================================
AIOS Long-Term Memory Storage
core/longterm/storage.py
===========================================================

Handles persistent storage of long-term memories.

Responsibilities
- Save, load, append, and delete memory entries.
- Operate only on the filepath explicitly assigned to this instance.

No retrieval logic.
No scoring logic.

Version 1.1
===========================================================
"""

import json
from pathlib import Path

from core.longterm.models import (
    MemoryEntry,
    MemoryCategory,
    ImportanceLevel,
)


class LongTermStorage:

    def __init__(self, filepath="data/longterm_memory.json"):
        """Initialize storage at the supplied path; callers can inject isolated test paths."""
        self.filepath = Path(filepath)
        self.filepath.parent.mkdir(parents=True, exist_ok=True)

    def load(self):
        """Load stored entries from this instance's file, returning an empty list when absent."""
        if not self.filepath.exists():
            return []

        with self.filepath.open("r", encoding="utf-8") as file:
            raw = json.load(file)

        memories = []
        for item in raw:
            memories.append(
                MemoryEntry(
                    id=item["id"],
                    timestamp=item["timestamp"],
                    title=item["title"],
                    summary=item["summary"],
                    category=MemoryCategory(item["category"]),
                    importance=ImportanceLevel(item["importance"]),
                    keywords=item.get("keywords", []),
                    source=item.get("source", "USER"),
                    last_accessed=item.get("last_accessed", ""),
                    access_count=item.get("access_count", 0),
                )
            )

        return memories

    def save(self, memories):
        """Replace this storage file with the supplied complete memory collection."""
        raw = [
            {
                "id": memory.id,
                "timestamp": memory.timestamp,
                "title": memory.title,
                "summary": memory.summary,
                "category": memory.category.value,
                "importance": memory.importance.value,
                "keywords": memory.keywords,
                "source": memory.source,
                "last_accessed": memory.last_accessed,
                "access_count": memory.access_count,
            }
            for memory in memories
        ]

        with self.filepath.open("w", encoding="utf-8") as file:
            json.dump(raw, file, indent=4, ensure_ascii=False)

    def append(self, memory):
        """Append one memory entry to this storage instance without changing other stores."""
        memories = self.load()
        memories.append(memory)
        self.save(memories)

    def delete(self, memory_id):
        """Delete one matching memory ID from this file and report whether it existed."""
        memories = self.load()
        retained = [memory for memory in memories if memory.id != memory_id]

        if len(retained) == len(memories):
            return False

        self.save(retained)
        return True
