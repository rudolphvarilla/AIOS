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



def test_storage_update_replaces_existing_record_without_changing_identity(tmp_path):
    """Update one existing ID while preserving its identity and unrelated records."""
    storage = LongTermStorage(tmp_path / "update-memory.json")
    original = _entry("fixture-update-stable-id", "Fixture Original Title")
    unrelated = _entry("fixture-update-unrelated", "Fixture Unrelated")
    storage.save([original, unrelated])

    replacement = _entry(original.id, "Fixture Updated Title")
    replacement.summary = "Updated synthetic fixture summary."
    replacement.source = "TEST_FIXTURE_UPDATED"

    assert storage.update(replacement) is True
    loaded = storage.load()
    assert [item.id for item in loaded] == [original.id, unrelated.id]
    assert loaded[0].title == "Fixture Updated Title"
    assert loaded[0].summary == "Updated synthetic fixture summary."
    assert loaded[0].source == "TEST_FIXTURE_UPDATED"
    assert loaded[1].title == unrelated.title


def test_storage_update_missing_id_returns_false_without_rewriting(tmp_path):
    """Do not create a record or touch persisted bytes when an update target is absent."""
    path = tmp_path / "missing-update.json"
    storage = LongTermStorage(path)
    existing = _entry("fixture-update-existing", "Fixture Existing")
    storage.save([existing])
    original = path.read_bytes()

    assert storage.update(_entry("fixture-update-missing", "Fixture Missing")) is False
    assert path.read_bytes() == original


def test_storage_update_rejects_invalid_entry_without_rewriting(tmp_path):
    """Validate an update candidate before touching an existing storage document."""
    path = tmp_path / "invalid-update.json"
    storage = LongTermStorage(path)
    existing = _entry("fixture-valid-update-existing", "Fixture Existing")
    storage.save([existing])
    original = path.read_bytes()
    invalid = _entry(existing.id, "Fixture Invalid Update")
    invalid.keywords = "not-a-list"

    with pytest.raises(MemoryStorageError, match="keywords"):
        storage.update(invalid)

    assert path.read_bytes() == original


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


def test_storage_rejects_duplicate_ids_on_save_without_overwriting(tmp_path):
    """Keep one stable identity per collection and preserve prior bytes on rejection."""
    path = tmp_path / "duplicate-save.json"
    storage = LongTermStorage(path)
    original_entry = _entry("fixture-original-duplicate", "Fixture Original")
    storage.save([original_entry])
    original = path.read_text(encoding="utf-8")

    first = _entry("fixture-duplicate-id", "Fixture First")
    second = _entry("fixture-duplicate-id", "Fixture Second")

    with pytest.raises(MemoryStorageError, match="Duplicate memory ID"):
        storage.save([first, second])

    assert path.read_text(encoding="utf-8") == original


def test_storage_rejects_duplicate_ids_when_loading(tmp_path):
    """Reject ambiguous persisted identity instead of returning duplicate memories."""
    path = tmp_path / "duplicate-load.json"
    first = _entry("fixture-duplicate-load", "Fixture First")
    second = _entry("fixture-duplicate-load", "Fixture Second")
    storage = LongTermStorage(path)
    storage.save([first])

    record = json.loads(path.read_text(encoding="utf-8"))[0]
    path.write_text(json.dumps([record, record]), encoding="utf-8")

    with pytest.raises(MemoryStorageError, match="Duplicate memory ID"):
        storage.load()


def test_storage_append_rejects_existing_id_and_preserves_collection(tmp_path):
    """Prevent append from silently creating two records with the same identity."""
    storage = LongTermStorage(tmp_path / "duplicate-append.json")
    existing = _entry("fixture-append-duplicate", "Fixture Existing")
    storage.save([existing])

    with pytest.raises(MemoryStorageError, match="Duplicate memory ID"):
        storage.append(_entry(existing.id, "Fixture Replacement"))

    loaded = storage.load()
    assert len(loaded) == 1
    assert loaded[0].title == "Fixture Existing"


def test_storage_atomic_replace_failure_preserves_existing_document(tmp_path, monkeypatch):
    """Keep the last valid document intact when the final atomic replacement fails."""
    import core.longterm.storage as storage_module

    path = tmp_path / "atomic-failure.json"
    storage = LongTermStorage(path)
    original_entry = _entry("fixture-atomic-original", "Fixture Atomic Original")
    storage.save([original_entry])
    original = path.read_bytes()

    def fail_replace(source, destination):
        """Simulate an operating-system failure at the atomic replacement boundary."""
        raise OSError("simulated replace failure")

    monkeypatch.setattr(storage_module.os, "replace", fail_replace)

    with pytest.raises(MemoryStorageError, match="could not be written atomically"):
        storage.save([_entry("fixture-atomic-new", "Fixture Atomic New")])

    assert path.read_bytes() == original
    assert list(tmp_path.glob(".atomic-failure.json.*.tmp")) == []
