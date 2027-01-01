import json

import pytest

pytestmark = [pytest.mark.memory_sandbox, pytest.mark.memory_regression]

from core.longterm.models import (
    ImportanceLevel,
    MemoryCategory,
    MemoryEntry,
    current_timestamp,
)
from core.longterm.storage import LongTermStorage, MemoryStorageError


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



def test_storage_rejects_non_list_document_without_rewriting_file(tmp_path):
    """Reject an invalid document root and preserve the original bytes."""
    path = tmp_path / "invalid-root.json"
    original = '{"not": "a memory list"}'
    path.write_text(original, encoding="utf-8")
    storage = LongTermStorage(path)

    with pytest.raises(MemoryStorageError, match="top-level JSON value must be a list"):
        storage.load()

    assert path.read_text(encoding="utf-8") == original


def test_storage_rejects_malformed_json_without_rewriting_file(tmp_path):
    """Report malformed JSON explicitly and leave the corrupt source untouched."""
    path = tmp_path / "malformed.json"
    original = '[{"id": "broken",'
    path.write_text(original, encoding="utf-8")
    storage = LongTermStorage(path)

    with pytest.raises(MemoryStorageError, match="invalid JSON"):
        storage.load()

    assert path.read_text(encoding="utf-8") == original


def test_storage_rejects_missing_required_record_field(tmp_path):
    """Reject incomplete persisted records instead of silently inventing required data."""
    path = tmp_path / "missing-field.json"
    path.write_text('[{"id": "fixture-only"}]', encoding="utf-8")
    storage = LongTermStorage(path)

    with pytest.raises(MemoryStorageError, match="missing required field"):
        storage.load()


def test_storage_rejects_invalid_enum_and_field_types(tmp_path):
    """Reject unknown enum values and malformed optional field types."""
    path = tmp_path / "invalid-fields.json"
    storage = LongTermStorage(path)
    valid = {
        "id": "fixture-invalid-enum",
        "timestamp": current_timestamp(),
        "title": "Fixture Invalid Enum",
        "summary": "Synthetic invalid record.",
        "category": "NOT_A_CATEGORY",
        "importance": "HIGH",
        "keywords": [],
        "source": "TEST_FIXTURE",
        "last_accessed": "",
        "access_count": 0,
    }
    path.write_text(json.dumps([valid]), encoding="utf-8")

    with pytest.raises(MemoryStorageError, match="category"):
        storage.load()

    valid["category"] = "GENERAL"
    valid["keywords"] = "not-a-list"
    path.write_text(json.dumps([valid]), encoding="utf-8")

    with pytest.raises(MemoryStorageError, match="keywords"):
        storage.load()


def test_storage_save_validates_before_truncating_existing_file(tmp_path):
    """Reject invalid entries before opening the destination for writing."""
    path = tmp_path / "preserve-on-invalid-save.json"
    original = '[{"existing": "preserve me"}]'
    path.write_text(original, encoding="utf-8")
    storage = LongTermStorage(path)
    invalid = _entry("fixture-invalid-save", "Invalid Save")
    invalid.keywords = "not-a-list"

    with pytest.raises(MemoryStorageError, match="keywords"):
        storage.save([invalid])

    assert path.read_text(encoding="utf-8") == original


def test_storage_loads_legacy_records_with_optional_defaults(tmp_path):
    """Keep records written before optional metadata fields were introduced readable."""
    path = tmp_path / "legacy-record.json"
    record = {
        "id": "fixture-legacy-optional",
        "timestamp": current_timestamp(),
        "title": "Fixture Legacy Record",
        "summary": "Synthetic legacy fixture.",
        "category": "GENERAL",
        "importance": "MEDIUM",
    }
    path.write_text(json.dumps([record]), encoding="utf-8")

    loaded = LongTermStorage(path).load()

    assert len(loaded) == 1
    assert loaded[0].keywords == []
    assert loaded[0].source == "USER"
    assert loaded[0].last_accessed == ""
    assert loaded[0].access_count == 0
