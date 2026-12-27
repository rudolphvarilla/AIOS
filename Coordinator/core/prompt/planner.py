"""
===========================================================
AIOS Prompt Planner
core/prompt/planner.py
===========================================================

Determines which prompt blocks should be included for the
current request.

The planner never builds prompts.

It only selects which blocks are required.

Version 4

Prompt Planner reads only from ExecutionPlan and DecisionEngine.

ExecutionPlan determines AIOS behavior.

Prompt Planner simply translates that plan into enabled
Prompt Blocks.
===========================================================
"""

from core.prompt.registry import PROMPT_BLOCKS


MANDATORY_PROMPTS = ["user"]


class PromptPlanner:

    def plan(self, state):
        plan = {name: False for name in PROMPT_BLOCKS}

        execution_plan = getattr(state, "plan", None)
        if execution_plan is not None:
            plan.update(execution_plan.prompt_flags)

            session_memory_triggers = ["previous", "last", "again", "continue"]
            longterm_triggers = ["remember", "favorite", "my", "prefer", "usually"]

            query = getattr(state, "user_input", "").lower()

            if any(trigger in query for trigger in session_memory_triggers):
                plan["memory"] = True

            if any(trigger in query for trigger in longterm_triggers):
                plan["longterm"] = True

            decision = getattr(state, "decision", None)
            if decision is not None:
                plan["search"] = decision.use_search

        for block in MANDATORY_PROMPTS:
            plan[block] = True

        user_profile = getattr(state, "user_profile", None)
        if user_profile is not None and hasattr(user_profile, "is_empty"):
            if not user_profile.is_empty():
                plan["profile"] = True

        if str(getattr(state, "tool_output", "") or "").strip():
            plan["tool"] = True

        return plan
