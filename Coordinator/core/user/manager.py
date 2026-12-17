"""
===========================================================
AIOS User Profile Manager
core/user/manager.py
===========================================================

Manages safe loading, progressive conversation updates,
and local persistence of `Coordinator/data/user_profile.json`
(kept untracked by git so personal data stays local).
===========================================================
"""

import json
import os
from pathlib import Path
import re

from core.user.profile import SCALAR_FIELDS, UserProfile, normalize_role


DEFAULT_PROFILE_PATH = (
    Path(__file__).resolve().parents[2] / "data" / "user_profile.json"
)
DEFAULT_COLLABORATOR_PROFILE_PATH = (
    Path(__file__).resolve().parents[2] / "data" / "collaborator_profile.json"
)

_INTERROGATIVE_PREFIXES = (
    "what ",
    "which ",
    "who ",
    "where ",
    "when ",
    "why ",
    "how ",
    "do ",
    "does ",
    "did ",
    "is ",
    "are ",
    "can ",
    "could ",
    "would ",
    "should ",
)

_NON_NAME_WORDS = {
    "a",
    "an",
    "at",
    "back",
    "here",
    "if",
    "in",
    "it",
    "later",
    "maybe",
    "now",
    "on",
    "please",
    "something",
    "that",
    "the",
    "there",
    "today",
    "tomorrow",
    "when",
}

_MAX_PREFERENCES = 8


class UserManager:
    """Loads, updates, and persists the local untracked UserProfile."""

    def __init__(
        self,
        storage_path: Path | str | None = None,
        role: str | None = None,
    ):
        resolved_role = (
            role if role is not None else os.getenv("AIOS_PROFILE_ROLE", "owner")
        )
        self.role = normalize_role(resolved_role)

        if storage_path is not None:
            candidate = Path(storage_path)
            if (
                self.role == "collaborator"
                and candidate.resolve() == DEFAULT_PROFILE_PATH.resolve()
            ):
                raise PermissionError(
                    "Collaborator profile cannot access owner user_profile.json."
                )
            self.storage_path = candidate
        elif self.role == "collaborator":
            self.storage_path = DEFAULT_COLLABORATOR_PROFILE_PATH
        else:
            self.storage_path = DEFAULT_PROFILE_PATH

        self.profile = self.load()

    def _base_profile(self) -> UserProfile:
        if self.role == "collaborator":
            return UserProfile.for_collaborator()
        return UserProfile(role="owner")

    def load(self) -> UserProfile:
        """Load the role-isolated profile from disk, falling back safely."""
        if not self.storage_path.exists():
            return self._base_profile()

        try:
            raw = self.storage_path.read_text(encoding="utf-8")
            data = json.loads(raw)
        except (OSError, ValueError):
            return self._base_profile()

        loaded = UserProfile.from_dict(data, default_role=self.role)
        loaded.role = self.role
        return loaded

    def save(self) -> Path:
        """Persist the current profile as UTF-8 JSON under the untracked data dir."""
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        payload = json.dumps(self.profile.to_dict(), indent=2, ensure_ascii=False)
        self.storage_path.write_text(payload + "\n", encoding="utf-8")
        return self.storage_path

    def reset(self) -> UserProfile:
        """Reset back to the safe empty base UserProfile for this role and persist."""
        self.profile = self._base_profile()
        self.save()
        return self.profile

    def update_fields(self, **fields) -> list[str]:
        """Update explicit profile fields and persist only if something changed."""
        changed: list[str] = []

        for field_name in SCALAR_FIELDS:
            if field_name not in fields:
                continue
            value = str(fields[field_name] or "").strip()
            if getattr(self.profile, field_name) != value:
                setattr(self.profile, field_name, value)
                changed.append(field_name)

        if "preferences" in fields and isinstance(fields["preferences"], list):
            normalized = UserProfile.from_dict(
                {"preferences": fields["preferences"]}
            ).preferences
            if self.profile.preferences != normalized:
                self.profile.preferences = normalized
                changed.append("preferences")

        if changed:
            self.save()

        return changed

    def add_preference(self, preference: str) -> bool:
        """Add a normalized response/content preference if not already present."""
        cleaned = str(preference or "").strip(" .,:;")
        if not cleaned or len(cleaned) > 80:
            return False

        key = cleaned.lower()
        if any(existing.lower() == key for existing in self.profile.preferences):
            return False

        self.profile.preferences.append(cleaned)
        if len(self.profile.preferences) > _MAX_PREFERENCES:
            self.profile.preferences = self.profile.preferences[-_MAX_PREFERENCES:]
        return True

    def observe_user_input(self, text: str) -> list[str]:
        """Extract explicit, declarative user details/preferences from text.

        Questions, slash commands, and non-personal queries are ignored so the
        safe base UserProfile never invents attributes.
        """
        raw = str(text or "").strip()
        if not raw or raw.startswith("/"):
            return []

        changed: list[str] = []
        clauses = self._declarative_clauses(raw)

        for clause in clauses:
            self._extract_identity(clause, changed)
            self._extract_response_preferences(clause, changed)

        deduped = list(dict.fromkeys(changed))
        if deduped:
            self.save()
        return deduped

    def _declarative_clauses(self, text: str) -> list[str]:
        """Split text into non-question clauses safe for profile extraction."""
        clauses = []
        for segment in re.finditer(r"[^.!?\n;]+([.!?\n;]|$)", text):
            chunk = segment.group(0)
            stripped = chunk.strip()
            if not stripped or stripped.endswith("?"):
                continue
            body = stripped.rstrip(".!;\n ").strip()
            lowered = body.lower()
            if any(lowered.startswith(prefix) for prefix in _INTERROGATIVE_PREFIXES):
                continue
            clauses.append(body)
        return clauses

    def _extract_identity(self, clause: str, changed: list[str]) -> None:
        """Extract explicit name, home location, timezone, and locale statements."""
        name_match = re.search(
            r"\b(?:my name is|call me)\s+([A-Za-z][A-Za-z0-9'._-]*(?:\s+[A-Za-z][A-Za-z0-9'._-]*){0,2})\b",
            clause,
            flags=re.IGNORECASE,
        )
        if name_match:
            candidate = name_match.group(1).strip()
            first_word = candidate.split()[0].lower()
            if first_word not in _NON_NAME_WORDS and len(candidate) <= 40:
                if self.profile.name != candidate:
                    self.profile.name = candidate
                    changed.append("name")

        location_match = re.search(
            r"\b(?:i live in|i[' ]?m based in|i am based in|my location is|i am from|i[' ]?m from)\s+([A-Za-z0-9][A-Za-z0-9 ,.'-]{1,40})$",
            clause,
            flags=re.IGNORECASE,
        )
        if location_match:
            location = location_match.group(1).strip(" .,:;")
            if location and self.profile.home_location != location:
                self.profile.home_location = location
                changed.append("home_location")

        tz_match = re.search(
            r"\bmy timezone is\s+([A-Za-z0-9_/+:-]{2,32})\b",
            clause,
            flags=re.IGNORECASE,
        )
        if tz_match:
            timezone = tz_match.group(1).strip()
            if timezone and self.profile.timezone != timezone:
                self.profile.timezone = timezone
                changed.append("timezone")

        locale_match = re.search(
            r"\b(?:my locale is|use locale)\s+([A-Za-z]{2,3}(?:[-_][A-Za-z0-9]{2,4})?)\b",
            clause,
            flags=re.IGNORECASE,
        )
        if locale_match:
            locale = locale_match.group(1).strip()
            if locale and self.profile.locale != locale:
                self.profile.locale = locale
                changed.append("locale")

    def _extract_response_preferences(self, clause: str, changed: list[str]) -> None:
        """Extract explicit answer length, style, and format preferences."""
        lowered = clause.lower()

        if re.search(
            r"\b(?:prefer\s+concise|concise\s+answers?|keep\s+(?:it|answers?)\s+(?:concise|brief|short)|be\s+brief|short\s+answers?|brief\s+answers?)\b",
            lowered,
        ):
            if self.profile.detail_level != "concise":
                self.profile.detail_level = "concise"
                changed.append("detail_level")
            if self.profile.response_style != "concise":
                self.profile.response_style = "concise"
                changed.append("response_style")
            return

        if re.search(
            r"\b(?:prefer\s+detailed|detailed\s+answers?|detailed\s+explanations?|thorough\s+answers?)\b",
            lowered,
        ):
            if self.profile.detail_level != "detailed":
                self.profile.detail_level = "detailed"
                changed.append("detail_level")
            if self.profile.response_style != "detailed":
                self.profile.response_style = "detailed"
                changed.append("response_style")
            return

        format_patterns = (
            (r"\b(?:bullet\s+points?|bullets)\b", "bullet points"),
            (r"\bstep[- ]by[- ]step\b", "step-by-step"),
            (r"\bplain\s+text\b", "plain text"),
        )
        for pattern, fmt in format_patterns:
            if re.search(r"\b(?:prefer|use|respond\s+in|answer\s+in|format)\b", lowered) and re.search(
                pattern, lowered
            ):
                if self.profile.preferred_format != fmt:
                    self.profile.preferred_format = fmt
                    changed.append("preferred_format")
                return

        pref_match = re.search(
            r"\b(?:remember\s+(?:that\s+)?)?(?:i\s+prefer|i\s+usually\s+want)\s+([^,;.!?]{3,80})$",
            clause,
            flags=re.IGNORECASE,
        )
        if pref_match:
            pref = pref_match.group(1).strip()
            if self.add_preference(pref):
                changed.append("preferences")
