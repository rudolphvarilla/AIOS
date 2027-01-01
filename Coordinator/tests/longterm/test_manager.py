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
