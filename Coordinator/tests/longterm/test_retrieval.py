import pytest

pytestmark = [pytest.mark.memory_sandbox, pytest.mark.memory_regression]

from core.longterm.manager import LongTermMemoryManager
from core.longterm.models import ImportanceLevel, MemoryCategory
from core.longterm.retrieval import LongTermRetrieval
from core.longterm.storage import LongTermStorage


def _memory(manager, memory_id, title, summary, keywords, timestamp="2027-01-01T00:00:00"):
    memory = manager.create(
        title=title,
        summary=summary,
        category=MemoryCategory.GENERAL,
        importance=ImportanceLevel.MEDIUM,
        keywords=keywords,
        source="TEST_FIXTURE",
    )
    memory.id = memory_id
    memory.timestamp = timestamp
    return memory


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


@pytest.mark.parametrize("query", ["", "   ", "!!!"])
def test_retrieval_ignores_empty_or_punctuation_only_queries(tmp_path, query):
    retrieval = LongTermRetrieval(LongTermStorage(tmp_path / "empty-query.json"))
    assert retrieval.retrieve(query) == []


@pytest.mark.parametrize("limit", [-1, None, True, 1.5, "five"])
def test_retrieval_rejects_invalid_limits(tmp_path, limit):
    retrieval = LongTermRetrieval(LongTermStorage(tmp_path / "invalid-limit.json"))
    with pytest.raises(ValueError):
        retrieval.retrieve("fixture", limit=limit)


def test_retrieval_limit_zero_does_not_load_or_write_storage(tmp_path):
    path = tmp_path / "limit-zero.json"
    storage = LongTermStorage(path)
    before = path.read_bytes() if path.exists() else None
    assert LongTermRetrieval(storage).retrieve("fixture", limit=0) == []
    after = path.read_bytes() if path.exists() else None
    assert after == before


def test_retrieval_uses_whole_words_and_normalizes_punctuation(tmp_path):
    storage = LongTermStorage(tmp_path / "whole-word.json")
    manager = LongTermMemoryManager(storage=storage)
    match = _memory(manager, "memory-a", "Japan Travel", "Japan itinerary", ["tokyo"])
    false_match = _memory(manager, "memory-b", "Seats", "Seating plan", ["chair"])
    manager.save(match)
    manager.save(false_match)

    retrieval = LongTermRetrieval(storage)
    assert retrieval.retrieve("japan?")[0].id == "memory-a"
    assert retrieval.retrieve("a") == []


def test_retrieval_matches_multiword_keywords_consecutively(tmp_path):
    storage = LongTermStorage(tmp_path / "keywords.json")
    manager = LongTermMemoryManager(storage=storage)
    match = _memory(manager, "memory-keyword", "Fixture", "Keyword fixture", ["red fox"])
    non_match = _memory(manager, "memory-other", "Fixture", "Other fixture", ["blue bird"])
    manager.save(match)
    manager.save(non_match)

    retrieval = LongTermRetrieval(storage)
    assert retrieval.retrieve("red fox")[0].id == "memory-keyword"
    assert retrieval.retrieve("fox red") == []


def test_retrieval_supports_cjk_substring_matching(tmp_path):
    storage = LongTermStorage(tmp_path / "cjk.json")
    manager = LongTermMemoryManager(storage=storage)
    memory = _memory(manager, "memory-cjk", "日本語の記憶", "東京の旅行", ["日本語"])
    manager.save(memory)

    assert LongTermRetrieval(storage).retrieve("日本") == [memory]


def test_retrieval_invalid_timestamp_uses_oldest_fallback(tmp_path):
    storage = LongTermStorage(tmp_path / "timestamps.json")
    manager = LongTermMemoryManager(storage=storage)
    invalid = _memory(manager, "memory-invalid", "Same", "Same", [], "not-a-timestamp")
    valid = _memory(manager, "memory-valid", "Same", "Same", [], "2027-01-01T00:00:00")
    manager.save(invalid)
    manager.save(valid)

    assert [item.id for item in LongTermRetrieval(storage).retrieve("same")] == [
        "memory-valid",
        "memory-invalid",
    ]


def test_retrieval_importance_bonus_applies_only_to_matching_memories(tmp_path):
    storage = LongTermStorage(tmp_path / "importance.json")
    manager = LongTermMemoryManager(storage=storage)
    high = manager.create(
        title="Matching fixture",
        summary="matching summary",
        category=MemoryCategory.GENERAL,
        importance=ImportanceLevel.HIGH,
        keywords=[],
        source="TEST_FIXTURE",
    )
    low = manager.create(
        title="Unrelated fixture",
        summary="unrelated summary",
        category=MemoryCategory.GENERAL,
        importance=ImportanceLevel.LOW,
        keywords=[],
        source="TEST_FIXTURE",
    )
    manager.save(high)
    manager.save(low)

    assert LongTermRetrieval(storage).retrieve("matching")[0].id == high.id


def test_retrieval_ties_sort_by_newest_then_id_and_preserve_source(tmp_path):
    path = tmp_path / "ordering.json"
    storage = LongTermStorage(path)
    manager = LongTermMemoryManager(storage=storage)
    older = _memory(manager, "memory-b", "Same", "Same", [], "2027-01-01T00:00:00")
    newer = _memory(manager, "memory-a", "Same", "Same", [], "2027-01-02T00:00:00")
    manager.save(older)
    manager.save(newer)
    before = path.read_bytes()

    results = LongTermRetrieval(storage).retrieve("same")

    assert [item.id for item in results] == ["memory-a", "memory-b"]
    assert all(item.source == "TEST_FIXTURE" for item in results)
    assert path.read_bytes() == before


def test_retrieval_uses_id_as_tie_break_for_equal_timestamps(tmp_path):
    storage = LongTermStorage(tmp_path / "id-order.json")
    manager = LongTermMemoryManager(storage=storage)
    first = _memory(manager, "memory-z", "Same", "Same", [])
    second = _memory(manager, "memory-a", "Same", "Same", [])
    manager.save(first)
    manager.save(second)

    assert [item.id for item in LongTermRetrieval(storage).retrieve("same")] == [
        "memory-a",
        "memory-z",
    ]
