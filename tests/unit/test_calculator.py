"""FR-006. specs/tools/calculator.md."""

import pytest

from agentic_assistant.tools.calculator import evaluate


@pytest.mark.parametrize(
    ("expression", "expected"),
    [
        ("2 + 2", "4"),
        ("(2+3)*4", "20"),
        ("1/2", "0.5"),
        ("-3 + 1", "-2"),
        ("2 ** 3", "8"),
    ],
)
def test_allowed_arithmetic(expression, expected):
    assert evaluate(expression) == expected


def test_division_by_zero():
    assert evaluate("1/0") == "Error: division by zero"


@pytest.mark.parametrize(
    "expression",
    ["", "   ", "__import__('os')", "os.system('ls')", "2 + (1", "abs(2)"],
)
def test_rejects_non_arithmetic(expression):
    assert evaluate(expression) == "Error: unsupported expression"


def test_rejects_huge_exponent():
    assert evaluate("2 ** 1001") == "Error: exponent too large"
