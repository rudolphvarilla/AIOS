"""
===========================================================
AIOS Long-Term Memory Storage
core/longterm/storage.py
===========================================================

Handles persistent storage of long-term memories.

Responsibilities
- Save, load, append, and delete memory entries.
- Validate the persisted JSON document and every memory record.
- Enforce unique memory identity within one stored collection.
- Replace persisted documents atomically after successful serialization.
- Operate only on the filepath explicitly assigned to this instance.

No retrieval logic.
No scoring logic.

Version 1.3
===========================================================
"""

import json
import os
import tempfile
from pathlib import Path

from core.longterm.models import (
    MemoryEntry,
    MemoryCategory,
    ImportanceLevel,
)


class MemoryStorageError(ValueError):
    """Raised when persisted memory data or a requested write violates its contract."""


class LongTermStorage:

    def __init__(self, filepath="data/longterm_memory.json"):
        """Initialize storage at the supplied path; callers can inject isolated test paths."""
        self.filepath = Path(filepath)
        self.filepath.parent.mkdir(parents=True, exist_ok=True)

    def load(self):
        """Load validated entries, returning an empty list only when the file is absent."""
        if not self.filepath.exists():
            return []

        try:
            raw_text = self.filepath.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as error:
            raise MemoryStorageError(
                f"Long-term memory file could not be read as UTF-8 text: {self.filepath}"
            ) from error

        try:
            raw = json.loads(raw_text)
        except json.JSONDecodeError as error:
            raise MemoryStorageError(
                f"Long-term memory file contains invalid JSON: {self.filepath}"
            ) from error

        if not isinstance(raw, list):
            raise MemoryStorageError(
                "Long-term memory document top-level JSON value must be a list."
            )

        memories = [
            self._deserialize_entry(item, index)
            for index, item in enumerate(raw)
        ]
        self._validate_unique_ids(memories)
        return memories

    def save(self, memories):
        """Validate and serialize the collection, then atomically replace the stored document."""
        if not isinstance(memories, (list, tuple)):
            raise MemoryStorageError("Memory collection to save must be a list or tuple.")

        raw = [
            self._serialize_entry(memory, index)
            for index, memory in enumerate(memories)
        ]
        self._validate_unique_ids(memories)

        temporary_path = None
        try:
            with tempfile.NamedTemporaryFile(
                mode="w",
                encoding="utf-8",
                dir=self.filepath.parent,
                prefix=f".{self.filepath.name}.",
                suffix=".tmp",
                delete=False,
            ) as file:
                temporary_path = Path(file.name)
                json.dump(raw, file, indent=4, ensure_ascii=False)
                file.flush()
                os.fsync(file.fileno())

            os.replace(temporary_path, self.filepath)
            temporary_path = None
        except (OSError, TypeError, ValueError) as error:
            raise MemoryStorageError(
                f"Long-term memory document could not be written atomically: {self.filepath}"
            ) from error
        finally:
            if temporary_path is not None:
                try:
                    temporary_path.unlink(missing_ok=True)
                except OSError:
                    pass

    def append(self, memory):
        """Append one validated memory entry without allowing an existing ID to be reused."""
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

    def update(self, memory):
        """Replace one existing memory by its stable ID; return False when it is absent."""
        self._serialize_entry(memory, 0)
        memories = self.load()
        for index, existing in enumerate(memories):
            if existing.id == memory.id:
                memories[index] = memory
                self.save(memories)
                return True
        return False

    def _validate_unique_ids(self, memories):
        """Reject repeated IDs so every persisted memory has one unambiguous identity."""
        seen_ids = set()
        for index, memory in enumerate(memories):
            if memory.id in seen_ids:
                raise MemoryStorageError(
                    f"Duplicate memory ID '{memory.id}' found at index {index}."
                )
            seen_ids.add(memory.id)

    def _deserialize_entry(self, item, index):
        """Validate one decoded JSON record and construct its typed MemoryEntry."""
        if not isinstance(item, dict):
            raise MemoryStorageError(
                f"Memory record at index {index} must be a JSON object."
            )

        required = ("id", "timestamp", "title", "summary", "category", "importance")
        for field_name in required:
            if field_name not in item:
                raise MemoryStorageError(
                    f"Memory record at index {index} is missing required field '{field_name}'."
                )

        for field_name in ("id", "timestamp", "title", "summary"):
            value = item[field_name]
            if not isinstance(value, str) or not value.strip():
                raise MemoryStorageError(
                    f"Memory record at index {index} field '{field_name}' must be a non-empty string."
                )

        try:
            category = MemoryCategory(item["category"])
        except (TypeError, ValueError) as error:
            raise MemoryStorageError(
                f"Memory record at index {index} has an invalid category."
            ) from error

        try:
            importance = ImportanceLevel(item["importance"])
        except (TypeError, ValueError) as error:
            raise MemoryStorageError(
                f"Memory record at index {index} has an invalid importance."
            ) from error

        keywords = item.get("keywords", [])
        if not isinstance(keywords, list) or any(
            not isinstance(keyword, str) for keyword in keywords
        ):
            raise MemoryStorageError(
                f"Memory record at index {index} field 'keywords' must be a list of strings."
            )

        source = item.get("source", "USER")
        if not isinstance(source, str) or not source.strip():
            raise MemoryStorageError(
                f"Memory record at index {index} field 'source' must be a non-empty string."
            )

        last_accessed = item.get("last_accessed", "")
        if not isinstance(last_accessed, str):
            raise MemoryStorageError(
                f"Memory record at index {index} field 'last_accessed' must be a string."
            )

        access_count = item.get("access_count", 0)
        if isinstance(access_count, bool) or not isinstance(access_count, int) or access_count < 0:
            raise MemoryStorageError(
                f"Memory record at index {index} field 'access_count' must be a non-negative integer."
            )

        return MemoryEntry(
            id=item["id"],
            timestamp=item["timestamp"],
            title=item["title"],
            summary=item["summary"],
            category=category,
            importance=importance,
            keywords=keywords,
            source=source,
            last_accessed=last_accessed,
            access_count=access_count,
        )

    def _serialize_entry(self, memory, index):
        """Validate one in-memory entry and convert it to the canonical JSON shape."""
        if not isinstance(memory, MemoryEntry):
            raise MemoryStorageError(
                f"Memory entry at index {index} must be a MemoryEntry instance."
            )

        for field_name in ("id", "timestamp", "title", "summary", "source", "last_accessed"):
            value = getattr(memory, field_name)
            allow_empty = field_name == "last_accessed"
            if not isinstance(value, str) or (not allow_empty and not value.strip()):
                raise MemoryStorageError(
                    f"Memory entry at index {index} field '{field_name}' has an invalid value."
                )

        if not isinstance(memory.category, MemoryCategory):
            raise MemoryStorageError(
                f"Memory entry at index {index} field 'category' must be a MemoryCategory."
            )

        if not isinstance(memory.importance, ImportanceLevel):
            raise MemoryStorageError(
                f"Memory entry at index {index} field 'importance' must be an ImportanceLevel."
            )

        if not isinstance(memory.keywords, list) or any(
            not isinstance(keyword, str) for keyword in memory.keywords
        ):
            raise MemoryStorageError(
                f"Memory entry at index {index} field 'keywords' must be a list of strings."
            )

        if (
            isinstance(memory.access_count, bool)
            or not isinstance(memory.access_count, int)
            or memory.access_count < 0
        ):
            raise MemoryStorageError(
                f"Memory entry at index {index} field 'access_count' must be a non-negative integer."
            )

        return {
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
