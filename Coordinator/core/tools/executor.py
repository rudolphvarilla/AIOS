"""
===========================================================
AIOS Tool Executor
core/tools/executor.py
===========================================================

Executes the selected registered tool (if available and
configured with a runner) before prompt building and answer
synthesis, recording `state.tool_output` and `state.tool_status`.
===========================================================
"""

from core.tools.registry import TOOLS


class ToolExecutor:
    """Executes registered AIOS tools selected by ToolManager."""

    def __init__(self, tools: dict | None = None):
        self.tools = tools if tools is not None else TOOLS

    def execute(self, state):
        """Invoke `state.selected_tool` if available; record execution status."""
        selected = getattr(state, "selected_tool", None)
        plan = getattr(state, "plan", None)
        requested_capability = getattr(plan, "tool_capability", None) if plan else None

        state.tool_output = ""
        if not selected:
            state.tool_status = "unavailable" if requested_capability else "skipped"
            return state

        config = self.tools.get(selected)
        if config is None or not getattr(config, "available", False):
            state.tool_status = "unavailable"
            return state

        runner = getattr(config, "runner", None)
        if runner is None:
            state.tool_status = "unavailable"
            return state

        try:
            if hasattr(runner, "run"):
                output = runner.run(state)
            elif callable(runner):
                output = runner(state)
            else:
                state.tool_status = "unavailable"
                return state
        except Exception as exc:
            state.tool_output = f"Tool {selected} failed: {exc}"
            state.tool_status = "error"
            return state

        state.tool_output = str(output or "").strip()
        state.tool_status = "executed" if state.tool_output else "skipped"
        return state
