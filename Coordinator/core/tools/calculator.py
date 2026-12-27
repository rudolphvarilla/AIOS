"""
===========================================================
AIOS Deterministic Calculator Tool
core/tools/calculator.py
===========================================================

Safely evaluates arithmetic expressions using Python's AST
(never `eval`) for Phase 4 tool-aware execution.
===========================================================
"""

import ast
import operator
import re


_BINARY_OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}

_UNARY_OPS = {
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}

_EXPR_PATTERN = re.compile(r"([0-9][0-9\s+\-*/%().]*[0-9)])")


def _eval_node(node: ast.AST) -> float | int:
    if isinstance(node, ast.Expression):
        return _eval_node(node.body)
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        if isinstance(node.value, bool):
            raise ValueError("Boolean values are not arithmetic operands")
        return node.value
    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPS:
        return _UNARY_OPS[type(node.op)](_eval_node(node.operand))
    if isinstance(node, ast.BinOp) and type(node.op) in _BINARY_OPS:
        left = _eval_node(node.left)
        right = _eval_node(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > 1000:
            raise ValueError("Exponent too large")
        return _BINARY_OPS[type(node.op)](left, right)
    raise ValueError(f"Unsupported arithmetic node: {type(node).__name__}")


class CalculatorTool:
    """Deterministic AST-backed arithmetic evaluator."""

    def extract_expression(self, text: str) -> str:
        """Extract an arithmetic expression containing at least one operator."""
        raw = str(text or "").strip()
        for match in _EXPR_PATTERN.finditer(raw):
            candidate = match.group(1).strip()
            if any(op in candidate for op in ("+", "-", "*", "/", "%")):
                return candidate
        return ""

    def evaluate(self, expression: str) -> str:
        """Safely evaluate an arithmetic expression and return formatted result."""
        expr = str(expression or "").strip()
        if not expr or len(expr) > 120:
            raise ValueError("Invalid arithmetic expression")
        tree = ast.parse(expr, mode="eval")
        value = _eval_node(tree)
        if isinstance(value, float) and value.is_integer():
            return str(int(value))
        return str(value)

    def run(self, state) -> str:
        """Execute calculator against `state.user_input`."""
        expr = self.extract_expression(getattr(state, "user_input", ""))
        if not expr:
            return ""
        result = self.evaluate(expr)
        return f"{expr} = {result}"
