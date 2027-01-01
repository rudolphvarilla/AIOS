import pytest

pytestmark = [pytest.mark.memory_sandbox, pytest.mark.memory_regression]

from core.longterm.models import (
    ImportanceLevel,
    MemoryCategory,
    MemoryEntry,
    current_timestamp,
)


def test_memory_entry_preserves_explicit_fixture_fields():
    """Assert model fields directly instead of printing an unverified example."""
    entry = MemoryEntry(
        id="fixture-model-6D20",
        timestamp=current_timestamp(),
        title="Fixture Model 6D20",
        summary="Synthetic model fixture only.",
        category=MemoryCategory.GENERAL,
        importance=ImportanceLevel.HIGH,
        keywords=["fixture-model-6d20"],
        source="TEST_FIXTURE",
    )

    assert entry.id == "fixture-model-6D20"
    assert entry.category is MemoryCategory.GENERAL
    assert entry.importance is ImportanceLevel.HIGH
    assert entry.source == "TEST_FIXTURE"
