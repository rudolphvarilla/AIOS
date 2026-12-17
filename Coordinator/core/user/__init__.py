"""
===========================================================
AIOS User Awareness Layer
core/user/__init__.py
===========================================================

Provides the safe base UserProfile model and UserManager
for progressive, untracked personalization that shapes model
answers for relevance and token efficiency.
"""

from core.user.profile import UserProfile
from core.user.manager import UserManager

__all__ = ["UserProfile", "UserManager"]
