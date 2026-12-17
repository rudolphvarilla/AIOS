"""
===========================================================
AIOS User Profile Model
core/user/profile.py
===========================================================

Defines UserProfile as a safe, neutral base model for a
fresh AIOS installation. When no user-specific details are
known, every field defaults to empty so prompts remain
unbiased and add zero token overhead.

As explicit user details and answer-shaping preferences
are learned from conversation, UserProfile narrows model
responses toward what the user actually wants (improving
relevance and token efficiency) while leaving deep
long-term memory and Graphify connections to later phases.
===========================================================
"""

from dataclasses import dataclass, field


SCALAR_FIELDS = (
    "name",
    "home_location",
    "timezone",
    "locale",
    "response_style",
    "detail_level",
    "preferred_format",
)

RESPONSE_PREFERENCE_FIELDS = (
    "response_style",
    "detail_level",
    "preferred_format",
)


VALID_ROLES = ("owner", "collaborator")


def normalize_role(role: object) -> str:
    """Normalize profile role to 'owner' or 'collaborator'."""
    cleaned = str(role or "").strip().lower()
    if cleaned in VALID_ROLES:
        return cleaned
    return "owner"


@dataclass
class UserProfile:
    """Safe base user profile that narrows responses once personalized."""

    role: str = "owner"
    name: str = ""
    home_location: str = ""
    timezone: str = ""
    locale: str = ""
    response_style: str = ""
    detail_level: str = ""
    preferred_format: str = ""
    preferences: list[str] = field(default_factory=list)

    @classmethod
    def for_collaborator(cls) -> "UserProfile":
        """Create an isolated safe starter UserProfile for a collaborator."""
        return cls(role="collaborator")

    @property
    def profile_tier(self) -> str:
        """Return 'base' on fresh/unconfigured installs, else 'personalized'."""
        return "base" if self.is_empty() else "personalized"

    def is_empty(self) -> bool:
        """Return True when no user-specific fields or preferences are set."""
        if any(getattr(self, name, "").strip() for name in SCALAR_FIELDS):
            return False
        return len(self.preferences) == 0

    def has_response_preferences(self) -> bool:
        """Return True when response-shaping preferences are configured."""
        if any(getattr(self, name, "").strip() for name in RESPONSE_PREFERENCE_FIELDS):
            return True
        return len(self.preferences) > 0

    def to_dict(self) -> dict:
        """Serialize the profile to a JSON-safe dictionary."""
        return {
            "role": normalize_role(self.role),
            "name": self.name,
            "home_location": self.home_location,
            "timezone": self.timezone,
            "locale": self.locale,
            "response_style": self.response_style,
            "detail_level": self.detail_level,
            "preferred_format": self.preferred_format,
            "preferences": list(self.preferences),
        }

    @classmethod
    def from_dict(cls, data: object, default_role: str = "owner") -> "UserProfile":
        """Build a UserProfile safely from untrusted or partial JSON data."""
        resolved_default = normalize_role(default_role)
        if not isinstance(data, dict):
            return cls(role=resolved_default)

        kwargs = {
            "role": normalize_role(data.get("role", resolved_default)),
        }
        for field_name in SCALAR_FIELDS:
            raw = data.get(field_name, "")
            kwargs[field_name] = str(raw).strip() if raw is not None else ""

        raw_prefs = data.get("preferences", [])
        cleaned_prefs: list[str] = []
        seen: set[str] = set()
        if isinstance(raw_prefs, list):
            for item in raw_prefs:
                text = str(item).strip() if item is not None else ""
                key = text.lower()
                if text and key not in seen:
                    seen.add(key)
                    cleaned_prefs.append(text)

        kwargs["preferences"] = cleaned_prefs
        return cls(**kwargs)

    def to_prompt_lines(self) -> list[str]:
        """Render compact, non-empty prompt lines for token-efficient guidance."""
        if self.is_empty():
            return []

        labels = (
            ("name", "Name"),
            ("home_location", "Location"),
            ("timezone", "Timezone"),
            ("locale", "Locale"),
            ("response_style", "Response Style"),
            ("detail_level", "Detail Level"),
            ("preferred_format", "Preferred Format"),
        )
        lines = []
        for field_name, label in labels:
            value = getattr(self, field_name, "").strip()
            if value:
                lines.append(f"{label:<17}: {value}")

        if self.preferences:
            lines.append(f"{'Preferences':<17}: {'; '.join(self.preferences)}")

        if self.has_response_preferences():
            lines.append(
                "Answer Guidance  : Tailor relevance and length to the preferences above."
            )

        return lines
