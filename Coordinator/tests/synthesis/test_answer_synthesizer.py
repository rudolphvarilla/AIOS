"""
Phase 4 - Grounded answer synthesis and provenance tests.
"""

from types import SimpleNamespace
import unittest
from unittest.mock import patch

from core import executor
from core.search.context import SearchContext
from core.search.fact_extractor import SearchFact
from core.state import AIOSState
from core.synthesis.synthesizer import AnswerSynthesizer


class AnswerSynthesizerTests(unittest.TestCase):
    def test_plain_general_response_stays_uncluttered(self):
        state = AIOSState(user_input="what is 2+2")
        result = AnswerSynthesizer().synthesize(state, "4")

        self.assertEqual(result.answer, "4")
        self.assertFalse(result.grounded)
        self.assertEqual(result.sources, [])
        self.assertEqual(result.caveat, "")

    def test_search_answer_preserves_sources_without_duplicating_cited_urls(self):
        context = SearchContext(
            topic="tallest mountain philippines",
            summary="Mount Apo is the tallest mountain in the Philippines at 2,954 m.",
            sources=[
                "https://en.wikipedia.org/wiki/Mount_Apo",
                "https://example.com/apo",
            ],
            fact_records=[
                SearchFact(
                    subject="Mount Apo",
                    predicate="elevation",
                    value="2,954 m",
                    source="https://en.wikipedia.org/wiki/Mount_Apo",
                    evidence="Mount Apo stands at 2,954 m.",
                    fact_type="measurement",
                    confidence=1.0,
                )
            ],
        )
        state = AIOSState(
            user_input="tallest mountain in the philippines",
            search_context=context,
        )

        result = AnswerSynthesizer().synthesize(
            state,
            "Mount Apo is the tallest mountain (https://en.wikipedia.org/wiki/Mount_Apo).",
        )
        self.assertTrue(result.grounded)
        self.assertEqual(result.fact_count, 1)
        self.assertIn("Sources:", result.answer)
        self.assertIn("- https://example.com/apo", result.answer)
        self.assertNotIn("- https://en.wikipedia.org/wiki/Mount_Apo", result.answer)

    def test_weather_query_without_live_measurements_adds_epistemic_caveat(self):
        generic_context = SearchContext(
            topic="current weather in philippines",
            summary="Get the Philippines weather forecast and radar maps.",
            sources=["https://www.accuweather.com/en/ph/philippines-weather"],
        )
        state = AIOSState(
            user_input="current weather in philippines",
            search_context=generic_context,
        )
        result = AnswerSynthesizer().synthesize(state, "Weather forecast page available.")
        self.assertIn("without direct live measurements", result.caveat)
        self.assertIn("without direct live measurements", result.answer)

        measured_context = SearchContext(
            topic="current weather in philippines",
            summary="Manila 32°C and partly cloudy.",
            sources=["https://www.metoffice.gov.uk/"],
        )
        measured_state = AIOSState(
            user_input="current weather in philippines",
            search_context=measured_context,
        )
        measured_result = AnswerSynthesizer().synthesize(measured_state, "Manila is 32°C.")
        self.assertEqual(measured_result.caveat, "")

    def test_executor_runs_tool_and_synthesis_pipeline(self):
        state = AIOSState(
            user_input="calculate 6 * 7",
            selected_model="qwen2.5:1.5b",
            selected_tool="Calculator",
            plan=SimpleNamespace(
                model_capability="GENERAL",
                tool_capability="MATH",
                complexity="LOW",
                prompt_flags={},
            ),
            decision=SimpleNamespace(use_search=False, background=False, reasoning="Local math"),
        )
        with patch.object(executor, "generate_response", return_value="The result is 42."):
            executor.execute(state)

        self.assertEqual(state.tool_status, "executed")
        self.assertEqual(state.tool_output, "6 * 7 = 42")
        self.assertIsNotNone(state.synthesis)
        self.assertTrue(state.synthesis.grounded)
        self.assertIn("Tool Provenance: Calculator (6 * 7 = 42)", state.response)


if __name__ == "__main__":
    unittest.main()
