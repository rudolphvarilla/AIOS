"""
===========================================================
AIOS User Profile Prompt Block
core/prompt/blocks/profile_block.py
===========================================================

Injects compact, user-specific preferences and context
from UserProfile when personalized details exist. Returns
an empty string for the safe empty base profile so fresh
installs incur zero prompt token overhead.
===========================================================
"""


class ProfileBlock:

    def enabled(self, state):
        profile = getattr(state, "user_profile", None)
        if profile is None or not hasattr(profile, "is_empty"):
            return False
        return not profile.is_empty()

    def build(self, state):
        profile = getattr(state, "user_profile", None)
        if profile is None or not hasattr(profile, "to_prompt_lines"):
            return ""

        lines = profile.to_prompt_lines()
        if not lines:
            return ""

        prompt = (
            "USER PROFILE\n"
            "--------------------\n"
            + "\n".join(lines)
            + "\n"
        )
        return prompt