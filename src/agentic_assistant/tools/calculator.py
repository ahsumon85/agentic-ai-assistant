"""Arithmetic tool. Spec: specs/tools/calculator.md. FR-006."""

from __future__ import annotations

import ast
import operator

from langchain_core.tools import tool

from agentic_assistant.limits import MAX_EXPONENT, MAX_EXPRESSION_CHARS

_BINOPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}
_UNARY = {ast.UAdd: operator.pos, ast.USub: operator.neg}


class CalculatorError(Exception):
    """A rejected expression. The message is the text after `Error: `."""


def evaluate(expression: str) -> str:
    if not isinstance(expression, str) or not expression.strip():
        return "Error: unsupported expression"
    if len(expression) > MAX_EXPRESSION_CHARS:
        return "Error: unsupported expression"
    try:
        tree = ast.parse(expression, mode="eval")
        value = _eval(tree.body)
    except CalculatorError as exc:
        return f"Error: {exc}"
    except ZeroDivisionError:
        return "Error: division by zero"
    except Exception:
        return "Error: unsupported expression"
    return _format(value)


def _eval(node: ast.AST) -> int | float:
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        if isinstance(node.value, bool):
            raise CalculatorError("unsupported expression")
        return node.value
    if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY:
        return _UNARY[type(node.op)](_eval(node.operand))
    if isinstance(node, ast.BinOp) and type(node.op) in _BINOPS:
        left = _eval(node.left)
        right = _eval(node.right)
        if isinstance(node.op, ast.Pow) and _exponent_too_big(right):
            raise CalculatorError("exponent too large")
        return _BINOPS[type(node.op)](left, right)
    raise CalculatorError("unsupported expression")


def _exponent_too_big(exponent: int | float) -> bool:
    try:
        return abs(float(exponent)) > MAX_EXPONENT
    except (TypeError, ValueError, OverflowError):
        return True


def _format(value: int | float) -> str:
    if isinstance(value, float) and value.is_integer() and abs(value) < 1e15:
        return str(int(value))
    return str(value)


@tool
def calculator(expression: str) -> str:
    """Evaluate one arithmetic expression. Use for math, not for code or variables."""
    return evaluate(expression)
