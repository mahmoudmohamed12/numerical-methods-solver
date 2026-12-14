"""Safe, shared mathematical-expression parsing.

This module is the single place where user-supplied text is turned into a
SymPy expression.  It is deliberately independent of the GUI so that it can be
unit-tested and reused by every numerical method.

Design notes
------------
* SymPy's own :func:`parse_expr` is used as the engine (no hand-written
  evaluator, no new ``eval`` call).  The namespace it receives is restricted to
  the whitelisted functions/constants below, and every identifier in the input
  is validated *before* parsing, so attribute access and arbitrary Python
  objects are impossible.
* Implicit multiplication (``2x``, ``2(x+1)``, ``(x+1)(x-1)``) is handled by
  SymPy's ``implicit_multiplication_application`` transformation.  ``^`` is
  converted to exponentiation by ``convert_xor``.
* Conventions (see README/PROJECT_CONTEXT): angles are in radians; ``ln`` is
  natural logarithm; ``log`` is base-10 (calculator convention); ``log10`` is
  base-10 and ``log2`` is base-2.  Names are case-sensitive.
"""

import io
import math
import tokenize

import sympy as sp
from sympy.parsing.sympy_parser import (
    convert_xor,
    implicit_multiplication_application,
    parse_expr,
    standard_transformations,
)


class ExpressionError(ValueError):
    """Raised when input is not a valid, supported mathematical expression."""


def _ln(value):
    """Natural logarithm (one argument only)."""
    return sp.log(value)


def _log(value, base=None):
    """Base-10 logarithm; an explicit base may be supplied as a second arg."""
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

_CONSTANTS = {
    "pi": sp.pi,
    "e": sp.E,
    "E": sp.E,
}

_ALLOWED_NAMES = frozenset(_FUNCTIONS) | frozenset(_CONSTANTS) | {"x"}

_ALLOWED_OPERATORS = frozenset(
    {"+", "-", "*", "/", "**", "^", "(", ")", ","}
)

_TRANSFORMATIONS = standard_transformations + (
    convert_xor,
    implicit_multiplication_application,
)

SUPPORTED_FUNCTIONS = (
    "ln", "log (base 10)", "log10", "log2", "sin", "cos", "tan",
    "asin", "acos", "atan", "sqrt", "exp", "abs", "sinh", "cosh", "tanh",
)


def supported_functions_text():
    """Human-readable list for GUI hints and error messages."""
    return ", ".join(SUPPORTED_FUNCTIONS)


def _validate_tokens(text):
    """Reject unknown names, unsupported operators, and stray characters."""
    try:
        tokens = list(tokenize.generate_tokens(io.StringIO(text).readline))
    except tokenize.TokenError as exc:
        raise ExpressionError(f"Malformed expression: {exc}") from exc
    except SyntaxError as exc:
        raise ExpressionError(f"Malformed expression: {exc}") from exc

    for token in tokens:
        if token.type == tokenize.NAME and token.string not in _ALLOWED_NAMES:
            raise ExpressionError(
                f"Unknown function or variable: '{token.string}'. "
                f"Use x and: {supported_functions_text()}, pi, e.")
        if token.type == tokenize.OP and token.string not in _ALLOWED_OPERATORS:
            raise ExpressionError(
                f"Unsupported operator or symbol: '{token.string}'.")
        if token.type == tokenize.STRING:
            raise ExpressionError(
                f"String literals are not supported: {token.string!r}.")
        if token.type == tokenize.ERRORTOKEN and token.string.strip():
            raise ExpressionError(
                f"Unsupported character: '{token.string}'.")


def _check_constant_is_real(expr):
    """Reject expressions with no variables that are not finite real numbers.

    Variable-dependent expressions are allowed to have partial domains (for
    example ``ln(x - 10)``); those are reported by the numerical method when an
    evaluation falls outside the domain.
    """
    try:
        value = complex(sp.N(expr))
    except (TypeError, ValueError, OverflowError) as exc:
        raise ExpressionError(
            "The expression does not evaluate to a finite real number.") from exc

    if not math.isfinite(value.real) or not math.isfinite(value.imag):
        raise ExpressionError(
            "The expression does not evaluate to a finite real number.")
    if abs(value.imag) > 1e-12:
        raise ExpressionError(
            "The expression is complex-valued, not a real function of x.")


def parse_expression(text, variable="x"):
    """Parse ``text`` into ``(sympy_expression, symbol)``.

    Raises :class:`ExpressionError` with a user-friendly message for empty
    input, unsupported names/characters, malformed syntax, extra variables, or
    non-real/non-finite constant expressions.
    """
    if not isinstance(text, str):
        raise ExpressionError("The expression must be text.")
    text = text.strip()
    if not text:
        raise ExpressionError("Please enter an expression for f(x).")

    _validate_tokens(text)

    symbol = sp.Symbol(variable)
    local_dict = dict(_FUNCTIONS)
    local_dict.update(_CONSTANTS)
    local_dict[variable] = symbol

    try:
        expr = parse_expr(
            text,
            local_dict=local_dict,
            transformations=_TRANSFORMATIONS,
            evaluate=True,
        )
    except ExpressionError:
        raise
    except Exception as exc:  # SymPy/parser exceptions -> friendly message
        raise ExpressionError(
            f"Could not parse the expression: {exc}") from exc

    if not isinstance(expr, sp.Basic):
        raise ExpressionError(
            "The input is not a single mathematical expression.")

    extra = expr.free_symbols - {symbol}
    if extra:
        names = ", ".join(sorted(str(s) for s in extra))
        raise ExpressionError(
            f"Use only the variable '{variable}'. Found: {names}")

    if symbol not in expr.free_symbols:
        _check_constant_is_real(expr)

    return expr, symbol
