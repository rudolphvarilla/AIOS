"""
===========================================================
AIOS Collaborator Recommendation Notifications
core/system/recommendations.py
===========================================================

Reads structured collaborator recommendation notifications
from `AIOS_STATE/RECOMMENDATIONS.md` so the main user is
alerted when a collaborator proposes a superseding fix,
tool/skill, or future-phase staged code in `future_proposals/`.
===========================================================
"""

from pathlib import Path
import re


DEFAULT_RECOMMENDATIONS_PATH = (
    Path(__file__).resolve().parents[3] / "AIOS_STATE" / "RECOMMENDATIONS.md"
)

_ACTIVE_STATUSES = {
    "PENDING_MAIN_USER_REVIEW",
}


def is_active_status(status: str) -> bool:
    """Return True if a recommendation still awaits main_user action."""
    normalized = str(status or "").strip().upper()
    if normalized in _ACTIVE_STATUSES:
        return True
    return normalized.startswith("STAGED_FOR_")


def load_recommendations(path: Path | str | None = None) -> list[dict[str, str]]:
    """Parse structured recommendation blocks from `AIOS_STATE/RECOMMENDATIONS.md`."""
    target = Path(path) if path is not None else DEFAULT_RECOMMENDATIONS_PATH
    if not target.is_file():
        return []

    try:
        content = target.read_text(encoding="utf-8")
    except OSError:
        return []

    entries: list[dict[str, str]] = []
    current: dict[str, str] | None = None

    for raw_line in content.splitlines():
        line = raw_line.strip()
        heading_match = re.match(r"^###\s+(REC-\S+)\s*(?:[—-]\s*(.+))?$", line)
        if heading_match:
            if current is not None:
                entries.append(current)
            current = {
                "id": heading_match.group(1).strip(),
                "title": (heading_match.group(2) or "").strip(),
                "status": "",
                "collaborator": "",
                "target_phase": "",
                "proposal_path": "",
                "summary": "",
            }
            continue

        if current is None:
            continue

        field_match = re.match(r"^-\s*\*\*([^*]+?):\*\*\s*(.+)$", line)
        if not field_match:
            continue

        key = field_match.group(1).strip().lower().replace(" ", "_")
        value = field_match.group(2).strip()
        if key in current:
            current[key] = value

    if current is not None:
        entries.append(current)

    return entries


def pending_recommendations(path: Path | str | None = None) -> list[dict[str, str]]:
    """Return recommendations awaiting main_user review or phase-start inspection."""
    return [
        entry
        for entry in load_recommendations(path)
        if is_active_status(entry.get("status", ""))
    ]


def format_recommendation_notice(entries: list[dict[str, str]]) -> str:
    """Format a concise console notification for pending recommendations."""
    if not entries:
        return ""

    lines = [
        f"\n[RECOMMENDATION NOTICE] {len(entries)} collaborator recommendation(s) pending review:"
    ]
    for entry in entries:
        rec_id = entry.get("id", "REC")
        title = entry.get("title") or entry.get("summary") or "Untitled recommendation"
        status = entry.get("status", "PENDING_MAIN_USER_REVIEW")
        target_phase = entry.get("target_phase") or "unspecified phase"
        collaborator = entry.get("collaborator") or "collaborator"
        lines.append(
            f"  - {rec_id} [{status}] ({collaborator} -> {target_phase}): {title}"
        )
    return "\n".join(lines)
