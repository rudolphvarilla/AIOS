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

from core.longterm.storage import LongTermStorage


class LongTermRetrieval:

    def __init__(self, storage=None):
        """Accept the same storage instance used by a manager or create default app storage."""
        self.storage = storage if storage is not None else LongTermStorage()

    def retrieve(self, query, limit=5):
        """Return the highest-scoring stored memories for the supplied query."""
        memories = self.storage.load()
        words = {word.lower() for word in query.split()}
        scored = []

        for memory in memories:
            score = self.score(memory, words)
            if score > 0:
                scored.append((score, memory))

        scored.sort(key=lambda item: item[0], reverse=True)
        return [memory for _, memory in scored[:limit]]

    def score(self, memory, words):
        """Score one memory by title, summary, keywords, and declared importance."""
        match_score = 0
        title = memory.title.lower()
        summary = memory.summary.lower()
        keywords = {keyword.lower() for keyword in memory.keywords}

        for word in words:
            if word in title:
                match_score += 10
            if word in summary:
                match_score += 5

        match_score += len(words & keywords) * 20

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
