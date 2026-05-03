"""
calcmate — beginner-friendly arithmetic in one function call.

    >>> from calcmate import calc
    >>> calc(21, 7)
    {'add': 28, 'sub': 14, 'mul': 147, 'div': 3.0, 'floordiv': 3}
    >>> calc(21, 7, '*')
    147
"""

from calcmate._calc import calc

__all__ = ["calc"]
__version__ = "0.1.0"