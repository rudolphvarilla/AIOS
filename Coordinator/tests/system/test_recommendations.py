"""
Phase 3.5 - Collaborator Recommendation Notification tests.
"""

from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest

from core.commands.handler import handle_command
from core.developer.manager import DeveloperMode
from core.state import AIOSState
from core.system.recommendations import (
    format_recommendation_notice,
    pending_recommendations,
)


class RecommendationsTests(unittest.TestCase):
    def test_parses_pending_and_staged_entries_and_ignores_resolved(self):
        sample = """# Collaborator Recommendations

### REC-2026-12-17-01 — Improve prompt caching
- **Collaborator:** collab_a
- **Target Phase:** phase-5
- **Proposal Path:** `future_proposals/phase-5/cache.py`
- **Status:** STAGED_FOR_PHASE_5
- **Summary:** Prototype cache helper.

### REC-2026-12-17-02 — Fix router edge case
- **Collaborator:** collab_b
- **Target Phase:** active
- **Proposal Path:** none
- **Status:** PENDING_MAIN_USER_REVIEW
- **Summary:** Supersedes interim routing helper.

### REC-2026-12-17-03 — Old idea
- **Collaborator:** collab_a
- **Target Phase:** phase-4
- **Proposal Path:** none
- **Status:** ANTIQUATED
- **Summary:** No longer needed.
"""
        with tempfile.TemporaryDirectory() as tmpdir:
            rec_path = Path(tmpdir) / "RECOMMENDATIONS.md"
            rec_path.write_text(sample, encoding="utf-8")

            pending = pending_recommendations(rec_path)
            self.assertEqual(
                [item["id"] for item in pending],
                ["REC-2026-12-17-01", "REC-2026-12-17-02"],
            )
            notice = format_recommendation_notice(pending)
            self.assertIn("2 collaborator recommendation(s) pending review", notice)
            self.assertIn("REC-2026-12-17-01", notice)
            self.assertIn("REC-2026-12-17-02", notice)

    def test_recommendations_command_runs_cleanly(self):
        state = AIOSState()
        developer = DeveloperMode()
        scheduler = SimpleNamespace()
        self.assertEqual(
            handle_command("/recommendations", None, state, developer, scheduler),
            "CONTINUE",
        )


if __name__ == "__main__":
    unittest.main()
