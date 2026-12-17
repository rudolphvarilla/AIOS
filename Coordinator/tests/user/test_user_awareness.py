"""
Phase 3.3 - User Awareness Layer tests.

Verifies UserProfile safe base defaults, progressive conversation updates,
untracked JSON persistence, PromptPlanner/ProfileBlock token-efficiency
gating, and /profile command handling.
"""

from pathlib import Path
from types import SimpleNamespace
import tempfile
import unittest

from unittest.mock import patch

from core.commands.handler import handle_command
from core.developer.manager import DeveloperMode
from core.prompt.blocks.profile_block import ProfileBlock
from core.prompt.builder import PromptBuilder
from core.prompt.planner import PromptPlanner
from core.state import AIOSState
from core.system.boot import AIOSBoot
from core.user.manager import (
    DEFAULT_COLLABORATOR_PROFILE_PATH,
    DEFAULT_PROFILE_PATH,
    UserManager,
)
from core.user.profile import UserProfile


class UserAwarenessTests(unittest.TestCase):
    def test_base_profile_starts_empty_and_safe(self):
        profile = UserProfile()

        self.assertTrue(profile.is_empty())
        self.assertEqual(profile.profile_tier, "base")
        self.assertFalse(profile.has_response_preferences())
        self.assertEqual(profile.to_prompt_lines(), [])
        self.assertTrue(UserProfile.from_dict("invalid").is_empty())

    def test_default_profile_path_is_inside_untracked_coordinator_data(self):
        self.assertEqual(DEFAULT_PROFILE_PATH.name, "user_profile.json")
        self.assertEqual(DEFAULT_PROFILE_PATH.parent.name, "data")
        self.assertEqual(DEFAULT_PROFILE_PATH.parents[1].name, "Coordinator")

    def test_manager_handles_missing_and_corrupt_json_safely(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            profile_path = Path(tmpdir) / "user_profile.json"
            manager = UserManager(storage_path=profile_path)
            self.assertTrue(manager.profile.is_empty())
            self.assertFalse(profile_path.exists())

            profile_path.write_text("{corrupt json", encoding="utf-8")
            reloaded = UserManager(storage_path=profile_path)
            self.assertTrue(reloaded.profile.is_empty())

    def test_progressive_updates_persist_and_reload(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            profile_path = Path(tmpdir) / "user_profile.json"
            manager = UserManager(storage_path=profile_path)

            changed = manager.observe_user_input(
                "My name is Rudolph. I live in Manila. My timezone is Asia/Manila. "
                "I prefer concise answers."
            )

            self.assertEqual(
                set(changed),
                {"name", "home_location", "timezone", "detail_level", "response_style"},
            )
            self.assertTrue(profile_path.exists())

            reloaded = UserManager(storage_path=profile_path)
            self.assertEqual(reloaded.profile.profile_tier, "personalized")
            self.assertEqual(reloaded.profile.name, "Rudolph")
            self.assertEqual(reloaded.profile.home_location, "Manila")
            self.assertEqual(reloaded.profile.timezone, "Asia/Manila")
            self.assertEqual(reloaded.profile.detail_level, "concise")
            self.assertEqual(reloaded.profile.response_style, "concise")

            reloaded.reset()
            self.assertTrue(reloaded.profile.is_empty())
            self.assertEqual(reloaded.profile.profile_tier, "base")

    def test_non_personal_queries_and_questions_do_not_mutate_profile(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            profile_path = Path(tmpdir) / "user_profile.json"
            manager = UserManager(storage_path=profile_path)

            for text in (
                "current weather in philippines",
                "tallest mountain in the philippines",
                "what is 2+2",
                "what is my name?",
                "where do i live?",
                "call me back later",
                "/profile",
            ):
                self.assertEqual(manager.observe_user_input(text), [])

            self.assertTrue(manager.profile.is_empty())
            self.assertFalse(profile_path.exists())

            changed = manager.observe_user_input("I prefer bullet points. What is 2+2?")
            self.assertEqual(changed, ["preferred_format"])
            self.assertEqual(manager.profile.preferred_format, "bullet points")

    def test_prompt_planner_and_profile_block_skip_empty_and_render_personalized(self):
        planner = PromptPlanner()
        block = ProfileBlock()
        builder = PromptBuilder()

        base_state = AIOSState(user_input="what is 2+2", user_profile=UserProfile())
        base_plan = planner.plan(base_state)
        self.assertFalse(base_plan["profile"])
        self.assertFalse(block.enabled(base_state))
        self.assertEqual(block.build(base_state), "")
        self.assertNotIn("USER PROFILE", builder.build(base_state))

        personalized = UserProfile(
            name="Rudolph",
            detail_level="concise",
            response_style="concise",
            preferred_format="bullet points",
        )
        rich_state = AIOSState(user_input="what is 2+2", user_profile=personalized)
        rich_plan = planner.plan(rich_state)
        self.assertTrue(rich_plan["profile"])
        self.assertTrue(block.enabled(rich_state))

        prompt = builder.build(rich_state)
        self.assertIn("USER PROFILE", prompt)
        self.assertIn("Detail Level     : concise", prompt)
        self.assertIn("Preferred Format : bullet points", prompt)
        self.assertLess(prompt.index("USER PROFILE"), prompt.index("USER QUESTION"))

    def test_boot_and_profile_commands_work_cleanly(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            profile_path = Path(tmpdir) / "user_profile.json"
            manager = UserManager(storage_path=profile_path)
            manager.observe_user_input("Keep answers brief.")

            state = AIOSState(user_profile=manager.profile)
            developer = DeveloperMode()
            scheduler = SimpleNamespace()

            self.assertEqual(
                handle_command("/profile", None, state, developer, scheduler, user_manager=manager),
                "CONTINUE",
            )
            self.assertEqual(
                handle_command("/profile reset", None, state, developer, scheduler, user_manager=manager),
                "CONTINUE",
            )
            self.assertTrue(state.user_profile.is_empty())

        services = AIOSBoot().initialize()
        self.assertIsNotNone(services.user_manager)

    def test_collaborator_profile_is_isolated_from_owner_profile(self):
        starter = UserProfile.for_collaborator()
        self.assertEqual(starter.role, "collaborator")
        self.assertTrue(starter.is_empty())

        self.assertEqual(
            DEFAULT_COLLABORATOR_PROFILE_PATH.name, "collaborator_profile.json"
        )
        self.assertEqual(
            DEFAULT_COLLABORATOR_PROFILE_PATH.parent, DEFAULT_PROFILE_PATH.parent
        )

        with self.assertRaises(PermissionError):
            UserManager(storage_path=DEFAULT_PROFILE_PATH, role="collaborator")

        with patch.dict("os.environ", {"AIOS_PROFILE_ROLE": "collaborator"}):
            with tempfile.TemporaryDirectory() as tmpdir:
                collab_path = Path(tmpdir) / "collaborator_profile.json"
                collab_mgr = UserManager(storage_path=collab_path)
                self.assertEqual(collab_mgr.role, "collaborator")
                self.assertEqual(collab_mgr.profile.role, "collaborator")

                collab_mgr.observe_user_input(
                    "My name is Alex. I prefer bullet points."
                )
                reloaded = UserManager(storage_path=collab_path, role="collaborator")
                self.assertEqual(reloaded.profile.name, "Alex")
                self.assertEqual(reloaded.profile.preferred_format, "bullet points")
                self.assertEqual(reloaded.profile.role, "collaborator")

                reloaded.reset()
                self.assertTrue(reloaded.profile.is_empty())
                self.assertEqual(reloaded.profile.role, "collaborator")


if __name__ == "__main__":
    unittest.main()
