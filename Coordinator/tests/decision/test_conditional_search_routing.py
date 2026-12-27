"""Regression coverage for conditional travel search decisions."""

from types import SimpleNamespace

from core.decision.engine import DecisionEngine


def _travel_context():
    """Provide the minimal context consumed by DecisionEngine for travel routing."""
    return SimpleNamespace(domains={"travel"})


def test_tallest_mountain_uses_search_for_source_backed_geography():
    """R2 must search even though its factual answer is not time-sensitive."""
    decision = DecisionEngine().decide(
        "tallest mountain in the philippines",
        context=_travel_context(),
    )

    assert decision.use_search is True
    assert decision.reasoning == "Factual geography requires source-backed information."


def test_non_factual_travel_request_remains_local_without_live_cues():
    """The R2 fix must not turn every non-live travel request into a search."""
    decision = DecisionEngine().decide(
        "help me plan a relaxing trip",
        context=_travel_context(),
    )

    assert decision.use_search is False
    assert decision.reasoning == "Travel handled locally."


def test_weather_search_beats_time_domain_regardless_of_set_order():
    """R1 must always select search when both time and weather domains match."""
    decision = DecisionEngine().decide(
        "current weather in philippines",
        context=SimpleNamespace(domains={"time", "weather"}),
    )

    assert decision.use_search is True
    assert decision.reasoning == "Weather requires live information."
