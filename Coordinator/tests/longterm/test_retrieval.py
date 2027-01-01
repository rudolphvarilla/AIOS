import pytest

pytestmark = [pytest.mark.memory_sandbox, pytest.mark.memory_regression]

from core.longterm.manager import LongTermMemoryManager
from core.longterm.models import ImportanceLevel, MemoryCategory
from core.longterm.retrieval import LongTermRetrieval
from core.longterm.storage import LongTermStorage


def test_retrieval_returns_only_explicitly_seeded_fixture_and_source(tmp_path):
    """Prove a synthetic token is retrieved from the injected store with its provenance."""
    storage = LongTermStorage(tmp_path / "retrieval-sandbox.json")
    manager = LongTermMemoryManager(storage=storage)
    seeded = manager.create(
        title="Fixture Zephyr 93D6",
        summary="The synthetic archive marker is VELVET-ORBIT-93D6.",
        category=MemoryCategory.GENERAL,
        importance=ImportanceLevel.CRITICAL,
        keywords=["velvet-orbit-93d6"],
        source="TEST_FIXTURE",
    )
    unrelated = manager.create(
        title="Fixture Copper 28A1",
        summary="A separate synthetic fixture with no matching token.",
        category=MemoryCategory.GENERAL,
        importance=ImportanceLevel.LOW,
        keywords=["copper-28a1"],
        source="TEST_FIXTURE",
    )
    manager.save(seeded)
    manager.save(unrelated)

    retrieval = LongTermRetrieval(storage=storage)
    results = retrieval.retrieve("VELVET-ORBIT-93D6")

    assert [item.id for item in results] == [seeded.id]
    assert results[0].summary.endswith("VELVET-ORBIT-93D6.")
    assert results[0].source == "TEST_FIXTURE"
    assert unrelated.id not in {item.id for item in results}

def test_cold_start_retrieval_returns_no_results(tmp_path):
    """Prove an empty isolated store cannot return facts from the model's prior knowledge."""
    storage = LongTermStorage(tmp_path / "cold-start-sandbox.json")
    retrieval = LongTermRetrieval(storage=storage)

    assert storage.load() == []
    assert retrieval.retrieve("VELVET-ORBIT-93D6") == []
