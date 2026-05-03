"""
quickcalc._calc
~~~~~~~~~~~~~~~
Core implementation of the calc() function.
"""

from typing import Dict, Union

# Type alias for a single numeric result or a safe-division error string
Result = Union[int, float, str]


def calc(
    a: Union[int, float],
    b: Union[int, float],
    op: str = None,
) -> Union[Result, Dict[str, Result]]:
    """Perform basic arithmetic on two numbers.

    Parameters
    ----------
    a : int or float
        First operand.
    b : int or float
        Second operand.
    op : str, optional
        One of '+', '-', '*', '/', '//'.
        When omitted, all five results are returned as a dict.

    Returns
    -------
    int, float, or str
        When *op* is given: the single result, or the string
        ``'Cannot divide by zero'`` if *b* is 0 and *op* is '/' or '//'.
    dict
        When *op* is omitted: keys are 'add', 'sub', 'mul', 'div',
        'floordiv'; division keys use the safe-error string when *b* is 0.

    Raises
    ------
    TypeError
        If *a* or *b* are not int/float, or *op* is not a string.
    ValueError
        If *op* is a string that is not one of the five supported operators.

    Examples
    --------
    >>> calc(21, 7)
    {'add': 28, 'sub': 14, 'mul': 147, 'div': 3.0, 'floordiv': 3}

    >>> calc(21, 7, '*')
    147

    >>> calc(10, 0)
    {'add': 10, 'sub': 10, 'mul': 0, 'div': 'Cannot divide by zero', 'floordiv': 'Cannot divide by zero'}
    """
    # --- input validation ---
    if not isinstance(a, (int, float)):
        raise TypeError(f"'a' must be int or float, got {type(a).__name__!r}")
    if not isinstance(b, (int, float)):
        raise TypeError(f"'b' must be int or float, got {type(b).__name__!r}")

    _SUPPORTED_OPS = {"+", "-", "*", "/", "//"}

    if op is not None:
        if not isinstance(op, str):
            raise TypeError(f"'op' must be a string, got {type(op).__name__!r}")
        if op not in _SUPPORTED_OPS:
            raise ValueError(
                f"Unsupported operator {op!r}. "
                f"Choose from: {', '.join(sorted(_SUPPORTED_OPS))}"
            )

    # --- helpers ---
    _ZERO_MSG = "Cannot divide by zero"

    def _safe_div(a, b):
        return a / b if b != 0 else _ZERO_MSG

    def _safe_floordiv(a, b):
        return a // b if b != 0 else _ZERO_MSG

    # --- single-operation mode ---
    if op is not None:
        ops = {
            "+":  lambda: a + b,
            "-":  lambda: a - b,
            "*":  lambda: a * b,
            "/":  lambda: _safe_div(a, b),
            "//": lambda: _safe_floordiv(a, b),
        }
        return ops[op]()

    # --- all-operations mode ---
    return {
        "add":      a + b,
        "sub":      a - b,
        "mul":      a * b,
        "div":      _safe_div(a, b),
        "floordiv": _safe_floordiv(a, b),
    }