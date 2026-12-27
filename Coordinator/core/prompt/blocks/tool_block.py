"""
===========================================================
AIOS Tool Result Prompt Block
core/prompt/blocks/tool_block.py
===========================================================

Injects verified deterministic tool execution output into
the prompt before model synthesis. Returns "" when no tool
ran so un-tooled requests add zero tokens.
===========================================================
"""


class ToolBlock:

    def enabled(self, state):
        return bool(str(getattr(state, "tool_output", "") or "").strip())

    def build(self, state):
        output = str(getattr(state, "tool_output", "") or "").strip()
        if not output:
            return ""

        tool_name = getattr(state, "selected_tool", None) or "Tool"
        return (
            "TOOL RESULT\n"
            "--------------------\n"
            f"Tool   : {tool_name}\n"
            f"Result : {output}\n"
        )
