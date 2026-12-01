# Tool: calculator

**Name**: `calculator`
**Code**: `src/agentic_assistant/tools/calculator.py`
**Confirmation**: never (read-only, no I/O)

## Purpose

Evaluate one arithmetic expression so the model does not do mental math.

## When to use

The user asks for a calculation: sums, differences, products, quotients,
powers, parentheses, or a unary minus.

## When not to use

Algebra with variables, unit conversion, dates, statistics over a data file,
or any expression that is not pure arithmetic. Do not use it to run code.

## Inputs

| Field | Type | Required | Rules |
| --- | --- | --- | --- |
| expression | string | yes | Length 1–200. Numbers, spaces, parentheses, and the operators `+ - * / // % **`. One unary `+` or `-` per number. |

## Outputs

A string of the numeric result. Integral values are rendered as integers
(`4`, not `4.0`). Non-integral values are rendered with `str` of the float.

## Errors

Returned as the tool output string. They do not raise out of the tool.

| Condition | Output |
| --- | --- |
| Empty, too long, or disallowed characters | `Error: unsupported expression` |
| Syntax the AST walker rejects (names, calls, attributes) | `Error: unsupported expression` |
| Exponent greater than 1000, or a power that would exceed 6 digits in the exponent magnitude | `Error: exponent too large` |
| Division or modulo by zero | `Error: division by zero` |

## Side effects

None.

## Examples

- `2 + 2` → `4`
- `(2 + 3) * 4` → `20`
- `__import__('os').system('ls')` → `Error: unsupported expression`
