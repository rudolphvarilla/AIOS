"""
===========================================================
AIOS Long-Term Memory Prompt Block
core/prompt/blocks/longterm_block.py
===========================================================

Builds the Long-Term Memory section of the prompt.

Only formats retrieved memories.

Retrieval is performed before PromptBuilder.

Version 1.0
===========================================================
"""


class LongTermBlock:

    def enabled(self, state):

        return bool(state.longterm_memories)

    # ==================================================

    def build(self, state):

        if not state.longterm_memories:

            return ""

        lines = []

        lines.append("LONG-TERM MEMORY")
        lines.append("--------------------")
        lines.append("")

        for index, memory in enumerate(state.longterm_memories[:5], start=1):

            lines.append(f"[{index}]")
            lines.append(f"ID     : {memory.id}")
            lines.append(f"Title  : {memory.title}")
            lines.append(f"Summary: {memory.summary}")
            lines.append(f"Source : {memory.source}")

            lines.append("")

        return "\n".join(lines)
