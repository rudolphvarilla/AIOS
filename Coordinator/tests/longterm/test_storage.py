import pytest

pytestmark = [pytest.mark.memory_sandbox, pytest.mark.memory_regression]

from core.longterm.models import (
    ImportanceLevel,
    MemoryCategory,
    MemoryEntry,
    current_timestamp,
)
from core.longterm.storage import LongTermStorage


def _entry(memory_id, title):
    """Build a distinctive synthetic fixture entry for isolated storage tests."""
    return MemoryEntry(
        id=memory_id,
        timestamp=current_timestamp(),
        title=title,
        summary="Synthetic regression fixture; not a real user fact.",
        category=MemoryCategory.GENERAL,
        importance=ImportanceLevel.HIGH,
        keywords=["fixture", memory_id],
        source="TEST_FIXTURE",
    )


def test_storage_round_trip_uses_only_injected_file(tmp_path):
    """Prove seeded fixture data survives reload without using application memory."""
    path = tmp_path / "isolated-memory.json"
    storage = LongTermStorage(path)
    entry = _entry("fixture-storage-7f31", "Fixture Atlas 7F31")

    storage.append(entry)

    loaded = LongTermStorage(path).load()
    assert [item.id for item in loaded] == [entry.id]
    assert loaded[0].source == "TEST_FIXTURE"
    assert not (tmp_path / "longterm_memory.json").exists()


def test_storage_delete_removes_only_requested_id(tmp_path):
    """Prove deletion is scoped to one ID in the explicitly injected store."""
    storage = LongTermStorage(tmp_path / "isolated-memory.json")
    first = _entry("fixture-delete-a91c", "Fixture Cedar A91C")
    second = _entry("fixture-keep-b82d", "Fixture Quartz B82D")
    storage.save([first, second])

    assert storage.delete(first.id) is True
    assert [item.id for item in storage.load()] == [second.id]
    assert storage.delete("missing-fixture-id") is False
