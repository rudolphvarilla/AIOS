import pytest

pytestmark = [pytest.mark.memory_sandbox, pytest.mark.memory_regression]

from core.longterm.manager import LongTermMemoryManager
from core.longterm.models import ImportanceLevel, MemoryCategory
from core.longterm.storage import LongTermStorage


def test_manager_create_save_load_and_delete_are_storage_injected(tmp_path):
    """Verify manager lifecycle and deletion against a dedicated synthetic store."""
    storage = LongTermStorage(tmp_path / "manager-sandbox.json")
    manager = LongTermMemoryManager(storage=storage)

    memory = manager.create(
        title="Fixture Meridian 4C29",
        summary="Synthetic test-only location token.",
        category=MemoryCategory.TRAVEL,
        importance=ImportanceLevel.HIGH,
        keywords=["fixture-meridian-4c29"],
        source="TEST_FIXTURE",
    )
    manager.save(memory)

    loaded = manager.load_all()
    assert len(loaded) == 1
    assert loaded[0].id == memory.id
    assert loaded[0].source == "TEST_FIXTURE"
    assert manager.delete(memory.id) is True
    assert manager.load_all() == []


def test_manager_update_uses_injected_storage_and_preserves_memory_id(tmp_path):
    """Verify manager updates remain on the injected backend and retain provenance."""
    storage = LongTermStorage(tmp_path / "manager-update-sandbox.json")
    manager = LongTermMemoryManager(storage=storage)
    memory = manager.create(
        title="Fixture Original Manager Title",
        summary="Original synthetic manager fixture.",
        source="TEST_FIXTURE",
    )
    manager.save(memory)

    memory.title = "Fixture Updated Manager Title"
    memory.summary = "Updated synthetic manager fixture."

    assert manager.update(memory) is True
    loaded = manager.load_all()
    assert len(loaded) == 1
    assert loaded[0].id == memory.id
    assert loaded[0].title == "Fixture Updated Manager Title"
    assert loaded[0].source == "TEST_FIXTURE"
    assert not (tmp_path / "longterm_memory.json").exists()


def test_manager_update_missing_memory_returns_false(tmp_path):
    """Report a missing update target without inserting a new memory."""
    manager = LongTermMemoryManager(
        storage=LongTermStorage(tmp_path / "manager-missing-update.json")
    )

    missing = manager.create(
        title="Fixture Missing Update",
        summary="Synthetic fixture that was never saved.",
        source="TEST_FIXTURE",
    )

    assert manager.update(missing) is False
    assert manager.load_all() == []
