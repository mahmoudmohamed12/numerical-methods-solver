"""Safe parsing of user math expressions into SymPy expressions.

Supported: variable x, numbers, + - * / ^ ** parentheses, implicit multiplication
(2x, 2(x+1)), constants pi/e, and common functions (sin, cos, tan, ln, log, sqrt, ...).
"""

import io
import tokenize

import sympy as sp
from sympy.parsing.sympy_parser import (
    convert_xor,
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)


class ExpressionError(ValueError):
    """Raised when the input expression is invalid or unsupported."""


def _ln(value):
    return sp.log(value)


def _log(value, base=None):
    # Calculator-style: log(x) is base 10; log(x, b) allows explicit base.
    return sp.log(value, 10) if base is None else sp.log(value, base)


def _log10(value):
    return sp.log(value, 10)


def _log2(value):
    return sp.log(value, 2)


_FUNCTIONS = {
    "ln": _ln,
    "log": _log,
    "log10": _log10,
    "log2": _log2,
    "sin": sp.sin,
    "cos": sp.cos,
    "tan": sp.tan,
    "asin": sp.asin,
    "acos": sp.acos,
    "atan": sp.atan,
    "sqrt": sp.sqrt,
    "exp": sp.exp,
    "abs": sp.Abs,
    "sinh": sp.sinh,
    "cosh": sp.cosh,
    "tanh": sp.tanh,
}

_CONSTANTS = {"pi": sp.pi, "e": sp.E, "E": sp.E}
_ALLOWED_NAMES = set(_FUNCTIONS) | set(_CONSTANTS) | {"x"}
_ALLOWED_OPERATORS = {"+", "-", "*", "/", "**", "^", "(", ")", ","}
_TRANSFORMATIONS = standard_transformations + (convert_xor, implicit_multiplication_application)

SUPPORTED_FUNCTIONS = (
    "ln, log (base 10), log10, log2, sin, cos, tan, asin, acos, atan, "
    "sqrt, exp, abs, sinh, cosh, tanh"
)


def supported_functions_text():
    return SUPPORTED_FUNCTIONS


def parse_expression(text, variable="x"):
    """Parse text into (sympy_expr, symbol). Raises ExpressionError on bad input."""
    if not isinstance(text, str) or not text.strip():
        raise ExpressionError("Please enter an expression for f(x).")
    text = text.strip()

    # Basic safety check: only allow known names/operators.
    try:
        tokens = list(tokenize.generate_tokens(io.StringIO(text).readline))
    except Exception as exc:
        raise ExpressionError(f"Malformed expression: {exc}") from exc

    for token in tokens:
        if token.type == tokenize.NAME and token.string not in _ALLOWED_NAMES:
            raise ExpressionError(f"Unknown name: '{token.string}'. Use x, pi, e, and supported functions.")
        if token.type == tokenize.OP and token.string not in _ALLOWED_OPERATORS:
            raise ExpressionError(f"Unsupported operator: '{token.string}'.")
        if token.type == tokenize.STRING:
            raise ExpressionError("String literals are not supported.")

    symbol = sp.Symbol(variable)
    local_dict = {**_FUNCTIONS, **_CONSTANTS, variable: symbol}

    try:
        expr = parse_expr(text, local_dict=local_dict, transformations=_TRANSFORMATIONS, evaluate=True)
    except Exception as exc:
        raise ExpressionError(f"Could not parse the expression: {exc}") from exc

    extra = expr.free_symbols - {symbol}
    if extra:
        names = ", ".join(sorted(str(s) for s in extra))
        raise ExpressionError(f"Use only '{variable}'. Found: {names}")

    return expr, symbol
