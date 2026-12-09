"""
===========================================================
AIOS Decision Engine
core/decision/engine.py
===========================================================

Determines which services execute before the model.

Decision Engine v4

Uses semantic domains produced by the Context Engine.

Version
4.0
===========================================================
"""

from dataclasses import dataclass

from core.decision.rules import DOMAIN_RULES


@dataclass
class Decision:

    use_search: bool

    background: bool

    reasoning: str


class DecisionEngine:

    def __init__(self):

        pass

    def decide(
        self,
        prompt: str,
        context=None,
        plan=None,
):

        prompt_lower = prompt.lower()

        # ---------------------------------
        # No semantic context
        # ---------------------------------

        if context is None:

            return Decision(

                use_search=False,

                background=False,

                reasoning="No semantic context."

            )

        # ---------------------------------
        # Evaluate semantic domains
        # ---------------------------------

        for domain in context.domains:

            rule = DOMAIN_RULES.get(domain)

            if rule is None:

                continue

            search = rule["search"]

            # -----------------------------
            # Always Search
            # -----------------------------

            if search is True:

                return Decision(

                    use_search=True,

                    background=rule["background"],

                    reasoning=rule["reason"]

                )

            # -----------------------------
            # Never Search
            # -----------------------------

            if search is False:

                return Decision(

                    use_search=False,

                    background=rule["background"],

                    reasoning=rule["reason"]

                )

            # -----------------------------
            # Conditional Search
            # -----------------------------

            if search == "conditional":

                if (
                    self._needs_live_information(prompt_lower)
                    or self._needs_external_facts(prompt_lower, domain)
                ):

                    return Decision(

                        use_search=True,

                        background=rule["background"],

                        reasoning=self._search_reason(prompt_lower, domain, rule)

                    )

                return Decision(

                    use_search=False,

                    background=rule["background"],

                    reasoning=f"{domain.capitalize()} handled locally."

                )

        # ---------------------------------
        # Execution Plan Overrides
        # ---------------------------------

        if plan is not None:

            if plan.browser:

                return Decision(

                    use_search=True,

                    background=False,

                    reasoning="Execution plan requests browser capability."

                )

        # ---------------------------------
        # Default
        # ---------------------------------

        return Decision(

            use_search=False,

            background=False,

            reasoning="General knowledge question."

        )

    # ==================================================
    # Search decision helpers
    # ==================================================

    def _search_reason(self, prompt: str, domain: str, rule: dict) -> str:
        """Describe whether a conditional-search decision needs live or factual evidence."""
        if self._needs_live_information(prompt):
            return rule["reason"]

        if self._needs_external_facts(prompt, domain):
            return "Factual geography requires source-backed information."

        return rule["reason"]

    def _needs_live_information(self, prompt: str):

        """Recognize requests whose answer changes over time."""

        LIVE_TERMS = (

            "today",
            "current",
            "latest",
            "recent",
            "now",
            "price",
            "schedule",
            "available",
            "availability",
            "news",
            "status",
            "forecast",
            "exchange rate",
            "flight",
            "hotel"

        )

        return any(term in prompt for term in LIVE_TERMS)

    def _needs_external_facts(self, prompt: str, domain: str) -> bool:
        """Recognize static factual travel questions that should not be answered from local memory.

        Travel is a mixed domain: itinerary planning can be handled locally,
        while questions seeking a geographic superlative need evidence. Keep
        the rule narrow and deterministic so it corrects the demonstrated R2
        failure without making every travel request a search request.
        """
        if domain != "travel":
            return False

        GEOGRAPHIC_FACT_CUES = (
            "tallest",
            "highest",
            "largest",
            "longest",
            "deepest",
        )

        return any(cue in prompt for cue in GEOGRAPHIC_FACT_CUES)
