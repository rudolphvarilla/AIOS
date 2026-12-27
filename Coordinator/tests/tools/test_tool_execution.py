"""
Phase 4 - Tool-aware execution tests.
"""

from types import SimpleNamespace
import unittest

from core.prompt.blocks.tool_block import ToolBlock
from core.prompt.builder import PromptBuilder
from core.prompt.planner import PromptPlanner
from core.state import AIOSState
from core.tools.calculator import CalculatorTool
from core.tools.executor import ToolExecutor
from core.tools.manager import ToolManager


class ToolExecutionTests(unittest.TestCase):
    def test_calculator_evaluates_arithmetic_and_rejects_code_injection(self):
        calc = CalculatorTool()
        self.assertEqual(calc.evaluate("(2 + 3) * 4"), "20")
        self.assertEqual(calc.run(SimpleNamespace(user_input="calculate 15 * 3 + 2")), "15 * 3 + 2 = 47")

        with self.assertRaises(ValueError):
            calc.evaluate("__import__('os').system('echo hi')")

    def test_tool_executor_runs_selected_math_tool_and_flags_unavailable(self):
        manager = ToolManager()
        math_tool = manager.select("MATH")
        self.assertIsNotNone(math_tool)
        self.assertEqual(math_tool.name, "Calculator")

        state = AIOSState(
            user_input="calculate 12 / 4",
            selected_tool=math_tool.name,
            plan=SimpleNamespace(tool_capability="MATH", prompt_flags={}),
        )
        ToolExecutor().execute(state)
        self.assertEqual(state.tool_status, "executed")
        self.assertEqual(state.tool_output, "12 / 4 = 3")

        missing_state = AIOSState(
            user_input="read doc",
            selected_tool=None,
            plan=SimpleNamespace(tool_capability="DOCUMENT_QA", prompt_flags={}),
        )
        ToolExecutor().execute(missing_state)
        self.assertEqual(missing_state.tool_status, "unavailable")
        self.assertEqual(missing_state.tool_output, "")

    def test_tool_block_and_prompt_planner_omit_when_empty_and_render_when_present(self):
        planner = PromptPlanner()
        block = ToolBlock()
        builder = PromptBuilder()

        empty_state = AIOSState(user_input="what is 2+2")
        self.assertFalse(planner.plan(empty_state)["tool"])
        self.assertFalse(block.enabled(empty_state))
        self.assertEqual(block.build(empty_state), "")

        tooled_state = AIOSState(
            user_input="calculate 12 / 4",
            selected_tool="Calculator",
            tool_output="12 / 4 = 3",
            tool_status="executed",
        )
        self.assertTrue(planner.plan(tooled_state)["tool"])
        self.assertTrue(block.enabled(tooled_state))
        prompt = builder.build(tooled_state)
        self.assertIn("TOOL RESULT", prompt)
        self.assertIn("12 / 4 = 3", prompt)
        self.assertLess(prompt.index("TOOL RESULT"), prompt.index("USER QUESTION"))


if __name__ == "__main__":
    unittest.main()
