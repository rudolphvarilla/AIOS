from types import SimpleNamespace

import pytest

from core.longterm.models import ImportanceLevel, MemoryCategory, MemoryEntry
from core.prompt.blocks.longterm_block import LongTermBlock


pytestmark = [pytest.mark.memory_sandbox, pytest.mark.memory_regression]


def _memory(memory_id, source="TEST_FIXTURE"):
    return MemoryEntry(
        id=memory_id,
        timestamp="2027-01-01T00:00:00",
        title="Fixture memory",
        summary="Synthetic long-term content.",
        category=MemoryCategory.GENERAL,
        importance=ImportanceLevel.MEDIUM,
        source=source,
    )


def test_longterm_block_renders_bounded_memories_with_sources():
    state = SimpleNamespace(longterm_memories=[_memory("memory-a")], working_memory=None)

    prompt = LongTermBlock().build(state)

    assert "LONG-TERM MEMORY" in prompt
    assert "ID     : memory-a" in prompt
    assert "Source : TEST_FIXTURE" in prompt
    assert "Synthetic long-term content." in prompt


def test_longterm_block_omits_empty_section():
    state = SimpleNamespace(longterm_memories=[], working_memory=None)

    assert LongTermBlock().build(state) == ""


def test_longterm_block_limits_rendering_to_five_memories():
    state = SimpleNamespace(
        longterm_memories=[_memory(f"memory-{index}") for index in range(6)]
    )

    prompt = LongTermBlock().build(state)

    assert "memory-4" in prompt
    assert "memory-5" not in prompt
