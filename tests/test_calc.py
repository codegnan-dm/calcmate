"""
tests/test_calc.py
~~~~~~~~~~~~~~~~~~
Full test suite for quickcalc.calc().

Run with:
    pytest                  # quiet, short tracebacks (configured in pyproject.toml)
    pytest -v               # verbose — shows every test name
    pytest --cov=quickcalc  # with coverage report
"""

import pytest
from calcmate import calc


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

ZERO_MSG = "Cannot divide by zero"


# ---------------------------------------------------------------------------
# 1. All-operations mode  (op omitted)
# ---------------------------------------------------------------------------

class TestAllOpsMode:
    """calc(a, b) with no operator returns a dict of all five results."""

    def test_returns_dict(self):
        result = calc(21, 7)
        assert isinstance(result, dict)

    def test_dict_has_all_keys(self):
        result = calc(21, 7)
        assert set(result.keys()) == {"add", "sub", "mul", "div", "floordiv"}

    def test_integers(self):
        assert calc(21, 7) == {
            "add": 28,
            "sub": 14,
            "mul": 147,
            "div": 3.0,
            "floordiv": 3,
        }

    def test_floats(self):
        result = calc(5.0, 2.5)
        assert result["add"] == pytest.approx(7.5)
        assert result["sub"] == pytest.approx(2.5)
        assert result["mul"] == pytest.approx(12.5)
        assert result["div"] == pytest.approx(2.0)
        assert result["floordiv"] == 2.0

    def test_mixed_int_and_float(self):
        result = calc(10, 3.0)
        assert result["div"] == pytest.approx(10 / 3.0)

    def test_negative_operands(self):
        result = calc(-6, 3)
        assert result["add"] == -3
        assert result["sub"] == -9
        assert result["mul"] == -18
        assert result["div"] == pytest.approx(-2.0)
        assert result["floordiv"] == -2

    def test_both_negative(self):
        result = calc(-8, -4)
        assert result["add"] == -12
        assert result["sub"] == -4
        assert result["mul"] == 32
        assert result["div"] == pytest.approx(2.0)
        assert result["floordiv"] == 2

    def test_zero_as_first_operand(self):
        result = calc(0, 5)
        assert result["add"] == 5
        assert result["sub"] == -5
        assert result["mul"] == 0
        assert result["div"] == pytest.approx(0.0)
        assert result["floordiv"] == 0

    def test_large_numbers(self):
        result = calc(10**9, 10**9)
        assert result["add"] == 2 * 10**9
        assert result["mul"] == 10**18

    def test_div_result_is_float(self):
        """Division should always return float, even for whole results."""
        result = calc(10, 2)
        assert isinstance(result["div"], float)


# ---------------------------------------------------------------------------
# 2. Single-operation mode  (op provided)
# ---------------------------------------------------------------------------

class TestSingleOpMode:
    """calc(a, b, op) returns a single scalar result."""

    @pytest.mark.parametrize("op, expected", [
        ("+",  28),
        ("-",  14),
        ("*",  147),
        ("/",  3.0),
        ("//", 3),
    ])
    def test_all_operators_integers(self, op, expected):
        assert calc(21, 7, op) == expected

    def test_add_floats(self):
        assert calc(1.5, 2.5, "+") == pytest.approx(4.0)

    def test_sub_floats(self):
        assert calc(5.5, 2.0, "-") == pytest.approx(3.5)

    def test_mul_floats(self):
        assert calc(2.5, 4.0, "*") == pytest.approx(10.0)

    def test_div_non_integer_result(self):
        assert calc(10, 3, "/") == pytest.approx(10 / 3)

    def test_floordiv_truncates(self):
        assert calc(10, 3, "//") == 3

    def test_floordiv_negative_truncates_toward_minus_inf(self):
        # Python floor division: -10 // 3 == -4, not -3
        assert calc(-10, 3, "//") == -4

    def test_add_with_zero(self):
        assert calc(42, 0, "+") == 42

    def test_mul_by_zero(self):
        assert calc(99, 0, "*") == 0

    def test_sub_to_negative(self):
        assert calc(3, 10, "-") == -7

    def test_single_op_returns_scalar_not_dict(self):
        result = calc(10, 2, "*")
        assert not isinstance(result, dict)


# ---------------------------------------------------------------------------
# 3. Division by zero — safe handling
# ---------------------------------------------------------------------------

class TestDivisionByZero:
    """Division by zero never raises; returns the safe error string."""

    def test_div_by_zero_all_ops_mode(self):
        result = calc(10, 0)
        assert result["div"] == ZERO_MSG
        assert result["floordiv"] == ZERO_MSG

    def test_non_division_ops_unaffected_by_zero_divisor(self):
        result = calc(10, 0)
        assert result["add"] == 10
        assert result["sub"] == 10
        assert result["mul"] == 0

    def test_div_by_zero_single_op(self):
        assert calc(10, 0, "/") == ZERO_MSG

    def test_floordiv_by_zero_single_op(self):
        assert calc(10, 0, "//") == ZERO_MSG

    def test_zero_divided_by_zero(self):
        result = calc(0, 0)
        assert result["div"] == ZERO_MSG
        assert result["floordiv"] == ZERO_MSG

    def test_negative_divided_by_zero(self):
        assert calc(-5, 0, "/") == ZERO_MSG

    def test_float_divided_by_zero(self):
        assert calc(3.14, 0, "/") == ZERO_MSG

    def test_zero_msg_is_string(self):
        result = calc(1, 0, "/")
        assert isinstance(result, str)


# ---------------------------------------------------------------------------
# 4. Input validation — TypeError
# ---------------------------------------------------------------------------

class TestTypeErrors:
    """Non-numeric operands and wrong op type raise TypeError."""

    def test_a_is_string(self):
        with pytest.raises(TypeError, match="'a' must be int or float"):
            calc("10", 5)

    def test_b_is_string(self):
        with pytest.raises(TypeError, match="'b' must be int or float"):
            calc(10, "5")

    def test_a_is_none(self):
        with pytest.raises(TypeError):
            calc(None, 5)

    def test_b_is_none(self):
        with pytest.raises(TypeError):
            calc(10, None)

    def test_a_is_list(self):
        with pytest.raises(TypeError):
            calc([10], 5)

    def test_op_is_integer(self):
        with pytest.raises(TypeError, match="'op' must be a string"):
            calc(10, 5, 1)

    def test_op_is_none_is_allowed(self):
        """op=None is the default and must not raise."""
        result = calc(10, 5, None)
        assert isinstance(result, dict)


# ---------------------------------------------------------------------------
# 5. Input validation — ValueError
# ---------------------------------------------------------------------------

class TestValueErrors:
    """Unrecognised operator strings raise ValueError."""

    @pytest.mark.parametrize("bad_op", [
        "x", "add", "plus", "**", "%", "÷", "", " ", "plus",
    ])
    def test_unsupported_operator(self, bad_op):
        with pytest.raises(ValueError, match="Unsupported operator"):
            calc(10, 5, bad_op)

    def test_error_message_lists_valid_ops(self):
        with pytest.raises(ValueError, match=r"\*"):
            calc(10, 5, "x")


# ---------------------------------------------------------------------------
# 6. Edge cases
# ---------------------------------------------------------------------------

class TestEdgeCases:
    """Boundary and unusual-but-valid inputs."""

    def test_both_operands_zero(self):
        result = calc(0, 0)
        assert result["add"] == 0
        assert result["mul"] == 0

    def test_very_small_floats(self):
        result = calc(0.001, 0.001, "+")
        assert result == pytest.approx(0.002)

    def test_very_large_floats(self):
        result = calc(1e300, 1e300, "+")
        assert result == pytest.approx(2e300)

    def test_integer_and_float_add(self):
        assert calc(1, 0.5, "+") == pytest.approx(1.5)

    def test_result_keys_order_is_consistent(self):
        """Dict keys must always appear in the documented order."""
        keys = list(calc(1, 1).keys())
        assert keys == ["add", "sub", "mul", "div", "floordiv"]

    def test_does_not_mutate_inputs(self):
        a, b = 10, 5
        calc(a, b)
        assert a == 10
        assert b == 5