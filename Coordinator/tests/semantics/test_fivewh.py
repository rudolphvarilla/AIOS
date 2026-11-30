"""
Phase 3.1.12 - 5WH regression tests.

These tests intentionally avoid an LLM. They validate the deterministic
5WH parsing contract and the search-answerability gate.
"""

import unittest

from core.semantics.fivewh import FiveWHResult, FiveWHUnderstanding
from core.search.context import SearchContext
from core.search.fivewh_validator import FiveWHValidator


class FiveWHTests(unittest.TestCase):

    def setUp(self):
        self.validator = FiveWHValidator()

    def context(self, summary="", locations=None, facts=None, entities=None):
        return SearchContext(
            topic="test",
            summary=summary,
            locations=locations or [],
            facts=facts or [],
            entities=entities or [],
            confidence=0.9,
        )

    def test_parse_json(self):
        engine = object.__new__(FiveWHUnderstanding)
        result = engine.parse(
            '{"who":"user","what":"weather forecast","when":"September 2026",'
            '"where":"Tokyo","why":"travel planning","how":"forecast",'
            '"confidence":0.9}'
        )

        self.assertEqual(result.who, "user")
        self.assertEqual(result.what, "weather forecast")
        self.assertEqual(result.when, "September 2026")
        self.assertEqual(result.where, "Tokyo")
        self.assertEqual(result.why, "travel planning")
        self.assertEqual(result.how, "forecast")
        self.assertEqual(result.confidence, 0.9)

    def test_explicit_requirements_align(self):
        fivewh = FiveWHResult(
            who="user",
            what="weather forecast",
            when="September 2026",
            where="Tokyo",
            why="none provided",
            how="forecast",
            confidence=1.0,
        )

        context = self.context(
            summary="Tokyo weather forecast for September 2026 with expected temperature and rainfall.",
            locations=["Tokyo"],
            facts=["September 2026 forecast"],
        )

        alignment = self.validator.validate(fivewh, context)

        self.assertGreaterEqual(alignment.score, 0.70)
        self.assertEqual(alignment.missing, [])

    def test_current_weather_requires_current_weather_evidence(self):
        fivewh = FiveWHResult(
            who="user",
            what="current weather",
            when="now",
            where="Philippines",
            why="none provided",
            how="weather conditions",
            confidence=1.0,
        )

        context = self.context(
            summary=(
                "Southwest Monsoon affecting western sections of the "
                "Philippines. A low pressure area was observed near "
                "northern Luzon."
            ),
            locations=["Philippines", "Luzon"],
            facts=[
                "Southwest Monsoon affecting the Philippines",
                "Low pressure area near northern Luzon",
            ],
        )

        alignment = self.validator.validate(fivewh, context)

        self.assertLess(alignment.score, 0.70)
        self.assertIn("what", alignment.missing)
        self.assertIn("when", alignment.missing)

    def test_current_weather_accepts_current_conditions_evidence(self):
        fivewh = FiveWHResult(
            who="user",
            what="current weather",
            when="now",
            where="Philippines",
            why="none provided",
            how="weather conditions",
            confidence=1.0,
        )

        context = self.context(
            summary=(
                "Current weather conditions in the Philippines: "
                "28°C with scattered rain, winds from the southwest "
                "at 12 km/h and high humidity."
            ),
            locations=["Philippines"],
            facts=[
                "Current temperature: 28°C",
                "Current conditions: scattered rain",
                "Current wind: southwest at 12 km/h",
            ],
        )

        alignment = self.validator.validate(fivewh, context)

        self.assertGreaterEqual(alignment.score, 0.70)
        self.assertNotIn("what", alignment.missing)
        self.assertNotIn("when", alignment.missing)

    def test_unrelated_results_fail_alignment(self):
        fivewh = FiveWHResult(
            who="user",
            what="weather forecast",
            when="September 2026",
            where="Tokyo",
            why="none provided",
            how="forecast",
            confidence=1.0,
        )

        context = self.context(
            summary="Tokyo hotels, restaurants, museums and train stations.",
            locations=["Tokyo"],
        )

        alignment = self.validator.validate(fivewh, context)

        self.assertLess(alignment.score, 0.70)
        self.assertIn("what", alignment.missing)

    def test_no_explicit_when_where_does_not_penalize(self):
        fivewh = FiveWHResult(
            who="user",
            what="weather",
            when="none provided",
            where="none provided",
            why="none provided",
            how="none provided",
            confidence=1.0,
        )

        context = self.context(
            summary="Current weather conditions and rainfall outlook.",
        )

        alignment = self.validator.validate(fivewh, context)

        self.assertEqual(alignment.slot_scores["when"], 1.0)
        self.assertEqual(alignment.slot_scores["where"], 1.0)

    def test_user_purpose_does_not_require_source_evidence(self):
        """An invented purpose cannot become a source-evidence requirement.

        This reproduces R2, where the semantic model returned a generic
        `to find information ...` purpose for a mountain question and valid
        Mount Apo evidence was rejected only because that private purpose did
        not appear in the search results.
        """
        engine = object.__new__(FiveWHUnderstanding)
        fivewh = engine.parse(
            '{"who":"user","what":"tallest mountain",'
            '"when":"none provided","where":"Philippines",'
            '"why":"to find information about the tallest mountain",'
            '"confidence":1.0}',
            query="tallest mountain in the philippines",
        )

        context = self.context(
            summary=(
                "Mount Apo is the highest mountain peak in the Philippines, "
                "with an elevation of 2,954 meters above sea level."
            ),
            locations=["Philippines"],
            facts=["Mount Apo is the highest mountain peak in the Philippines"],
        )

        alignment = self.validator.validate(fivewh, context)

        self.assertEqual(fivewh.why, "none provided")
        self.assertEqual(alignment.slot_scores["why"], 1.0)
        self.assertNotIn("why", alignment.missing)
        self.assertEqual(alignment.missing, [])


if __name__ == "__main__":
    unittest.main()
