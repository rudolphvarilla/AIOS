"""
===========================================================
AIOS Answer Synthesizer
core/synthesis/synthesizer.py
===========================================================

Phase 4 deterministic synthesis stage executed after model
generation. Preserves source provenance and tool attribution
without adding extra LLM round-trips or latency.

Responsibilities:
- Attach verified `Sources:` provenance for search-backed answers.
- Flag missing live measurements when weather/live snippets are only
  generic directory pages (preventing silent model over-claiming).
- Record tool attribution or unavailable-tool notices cleanly.
- Keep plain general answers (no search, no tool) uncluttered.
===========================================================
"""

from dataclasses import dataclass, field
import re


_LIVE_WEATHER_MEASUREMENT_RE = re.compile(
    r"(?:\b\d+(?:\.\d+)?\s*(?:°\s*[cf]|celsius|fahrenheit|km/h|mph|%)"
    r"|\b(?:sunny|cloudy|partly\s+cloudy|mostly\s+cloudy|overcast|rain|rainshowers"
    r"|thunderstorm|drizzle|clear\s+skies)\b)",
    flags=re.IGNORECASE,
)


@dataclass
class SynthesisResult:
    """Structured provenance and grounding summary for the final response."""

    answer: str
    grounded: bool = False
    sources: list[str] = field(default_factory=list)
    fact_count: int = 0
    tool_name: str | None = None
    tool_status: str | None = None
    caveat: str = ""


class AnswerSynthesizer:
    """Applies deterministic Phase 4 provenance and grounding rules."""

    def __init__(self, max_sources: int = 5):
        self.max_sources = max_sources

    def synthesize(self, state, raw_response: str) -> SynthesisResult:
        """Finalize `raw_response` with deterministic provenance and caveats."""
        answer = str(raw_response or "").strip()
        search_context = getattr(state, "search_context", None)
        tool_name = getattr(state, "selected_tool", None)
        tool_status = getattr(state, "tool_status", None) or "skipped"
        tool_output = str(getattr(state, "tool_output", "") or "").strip()

        sources = self._collect_sources(search_context)
        fact_count = len(getattr(search_context, "fact_records", []) or []) if search_context else 0
        caveat = self._build_caveat(state, search_context, tool_status)

        sections = [answer] if answer else []

        if caveat and caveat not in answer:
            sections.append(caveat)

        if tool_status == "executed" and tool_output:
            tool_note = f"Tool Provenance: {tool_name or 'Tool'} ({tool_output})"
            if tool_output not in answer and tool_note not in answer:
                sections.append(tool_note)

        formatted_sources = self._format_sources(sources)
        if formatted_sources:
            missing_sources = [
                src for src in formatted_sources if src not in answer
            ]
            if missing_sources:
                source_lines = ["Sources:"] + [
                    f"- {src}" for src in missing_sources
                ]
                sections.append("\n".join(source_lines))

        final_answer = "\n\n".join(part for part in sections if part)
        grounded = bool(sources or (tool_status == "executed" and tool_output))

        return SynthesisResult(
            answer=final_answer,
            grounded=grounded,
            sources=formatted_sources,
            fact_count=fact_count,
            tool_name=tool_name,
            tool_status=tool_status,
            caveat=caveat,
        )

    def _collect_sources(self, search_context) -> list[str]:
        """Collect unique ordered source URLs from SearchContext and facts."""
        if search_context is None:
            return []

        raw_sources: list[str] = []
        for item in getattr(search_context, "sources", []) or []:
            if item:
                raw_sources.append(str(item).strip())

        for fact in getattr(search_context, "fact_records", []) or []:
            source = getattr(fact, "source", "")
            if source:
                raw_sources.append(str(source).strip())

        unique: list[str] = []
        seen: set[str] = set()
        for src in raw_sources:
            if not src or src in seen:
                continue
            seen.add(src)
            unique.append(src)
            if len(unique) >= self.max_sources:
                break
        return unique

    def _format_sources(self, sources: list[str]) -> list[str]:
        """Keep full HTTP(S) URLs and shorten opaque redirect tokens."""
        formatted: list[str] = []
        for src in sources:
            if src.startswith(("http://", "https://")):
                formatted.append(src)
            elif len(src) > 64:
                formatted.append(f"{src[:48]}... (redirect link)")
            else:
                formatted.append(src)
        return formatted

    def _build_caveat(self, state, search_context, tool_status: str) -> str:
        """Return an epistemic caveat when evidence lacks direct observations."""
        plan = getattr(state, "plan", None)
        requested_tool = getattr(plan, "tool_capability", None) if plan else None

        if tool_status == "unavailable" and requested_tool:
            return (
                f"Note: Requested tool capability ({requested_tool}) is currently "
                "unavailable."
            )

        if search_context is None:
            return ""

        query_lower = str(getattr(state, "user_input", "") or "").lower()
        if "weather" not in query_lower:
            return ""

        evidence_parts = [str(getattr(search_context, "summary", "") or "")]
        for fact in getattr(search_context, "fact_records", []) or []:
            evidence_parts.append(str(getattr(fact, "evidence", "") or ""))
            evidence_parts.append(str(getattr(fact, "value", "") or ""))

        combined = " ".join(evidence_parts)
        if not _LIVE_WEATHER_MEASUREMENT_RE.search(combined):
            return (
                "Note: Retrieved snippets were general forecast pages without "
                "direct live measurements; verify current readings in the sources below."
            )

        return ""
