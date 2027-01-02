"""
===========================================================
AIOS Long-Term Memory Retrieval
core/longterm/retrieval.py
===========================================================

Retrieves relevant memories using keyword matching and importance weighting.

Storage is injectable so tests can prove retrieval from an isolated, seeded store.

Version 1.1
===========================================================
"""

from datetime import datetime, timezone
import unicodedata

from core.longterm.storage import LongTermStorage


def _trim_edge_punctuation(value):
    """Remove punctuation/symbols at word edges while keeping internal marks."""
    start = 0
    end = len(value)
    while start < end and unicodedata.category(value[start])[0] in {"P", "S"}:
        start += 1
    while end > start and unicodedata.category(value[end - 1])[0] in {"P", "S"}:
        end -= 1
    return value[start:end]


def _normalize_tokens(value):
    """Return casefolded whitespace tokens with only edge punctuation removed."""
    if not isinstance(value, str):
        return []
    return [
        token
        for raw_token in value.casefold().split()
        if (token := _trim_edge_punctuation(raw_token))
    ]


def _contains_cjk(value):
    """Identify CJK text that should retain substring matching semantics."""
    return any(
        "\u3040" <= character <= "\u30ff"
        or "\u3400" <= character <= "\u4dbf"
        or "\u4e00" <= character <= "\u9fff"
        or "\uf900" <= character <= "\ufaff"
        for character in value
    )


def _parse_timestamp(value):
    """Parse an ISO timestamp into UTC, using the oldest value on invalid input."""
    fallback = datetime.min.replace(tzinfo=timezone.utc)
    if not isinstance(value, str) or not value:
        return fallback
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return fallback
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


class LongTermRetrieval:

    def __init__(self, storage=None):
        """Accept the same storage instance used by a manager or create default app storage."""
        self.storage = storage if storage is not None else LongTermStorage()

    def retrieve(self, query, limit=5):
        """Return deterministic, relevant memories without mutating storage."""
        if isinstance(limit, bool) or not isinstance(limit, int) or limit < 0:
            raise ValueError("limit must be a non-negative integer")
        if limit == 0:
            return []
        if not isinstance(query, str):
            raise ValueError("query must be a string")

        query_tokens = _normalize_tokens(query)
        if not query_tokens:
            return []

        memories = self.storage.load()
        scored = []

        for memory in memories:
            score = self.score(memory, query_tokens)
            if score > 0:
                scored.append((score, _parse_timestamp(memory.timestamp), memory))

        scored.sort(
            key=lambda item: (
                -item[0],
                -item[1].toordinal(),
                -item[1].hour,
                -item[1].minute,
                -item[1].second,
                -item[1].microsecond,
                item[2].id,
            )
        )
        return [memory for _, _, memory in scored[:limit]]

    def score(self, memory, words):
        """Score one memory by title, summary, keywords, and declared importance."""
        query_tokens = list(words)
        query_set = set(query_tokens)
        match_score = 0
        title_tokens = set(_normalize_tokens(memory.title))
        summary_tokens = set(_normalize_tokens(memory.summary))
        title_text = " ".join(_normalize_tokens(memory.title))
        summary_text = " ".join(_normalize_tokens(memory.summary))

        for word in query_set:
            if (word in title_tokens) or (_contains_cjk(word) and word in title_text):
                match_score += 10
            if (word in summary_tokens) or (_contains_cjk(word) and word in summary_text):
                match_score += 5

        query_text = " ".join(query_tokens)
        for keyword in memory.keywords:
            keyword_tokens = _normalize_tokens(keyword)
            if not keyword_tokens:
                continue
            if any(_contains_cjk(token) for token in keyword_tokens):
                if "".join(keyword_tokens) in "".join(query_tokens):
                    match_score += 20
                continue
            width = len(keyword_tokens)
            if any(
                query_tokens[index:index + width] == keyword_tokens
                for index in range(len(query_tokens) - width + 1)
            ):
                match_score += 20

        if match_score == 0:
            return 0

        score = match_score

        match memory.importance.value:
            case "LOW":
                score += 1
            case "MEDIUM":
                score += 3
            case "HIGH":
                score += 6
            case "CRITICAL":
                score += 10

        return score
