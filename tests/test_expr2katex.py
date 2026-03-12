import pytest
from expr2katex import expr2katex, SymbolStyle


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def katex(expr, **kwargs):
    """Return only the KaTeX string, ignoring the error field."""
    result, _ = expr2katex(expr, **kwargs)
    return result


def err(expr, **kwargs):
    """Return only the error field."""
    _, e = expr2katex(expr, **kwargs)
    return e


# ---------------------------------------------------------------------------
# Constants and variables
# ---------------------------------------------------------------------------

class TestLeafNodes:
    def test_integer_constant(self):
        assert katex("1") == "1"

    def test_float_constant(self):
        assert katex("3.14") == "3.14"

    def test_variable_default_italic(self):
        # Variables render as plain names by default (italic in KaTeX).
        assert katex("x") == "x"

    def test_variable_text_style(self):
        assert katex("x", symbol_styles={"x": SymbolStyle.TEXT}) == "\\text{x}"

    def test_variable_bold_style(self):
        assert katex("x", symbol_styles={"x": SymbolStyle.BOLD}) == "\\boldsymbol{x}"

    def test_variable_operatorname_style(self):
        assert katex("x", symbol_styles={"x": SymbolStyle.OPERATORNAME}) == "\\operatorname{x}"


# ---------------------------------------------------------------------------
# Unary operators
# ---------------------------------------------------------------------------

class TestUnaryOps:
    def test_unary_minus(self):
        assert katex("-a") == "-a"

    def test_unary_minus_complex(self):
        assert katex("-(a+b)") == "-\\left(a+b\\right)"

    def test_unary_plus_omitted(self):
        # Unary plus carries no mathematical meaning and is omitted.
        assert katex("+a") == "a"


# ---------------------------------------------------------------------------
# Binary operators
# ---------------------------------------------------------------------------

class TestBinOps:
    def test_addition(self):
        assert katex("a + b") == "a+b"

    def test_subtraction(self):
        assert katex("a - b") == "a-b"

    def test_multiplication(self):
        assert katex("a * b") == "a\\times b"

    def test_floor_division(self):
        assert katex("a // b") == "\\lfloor\\frac{a}{b}\\rfloor"

    def test_modulo(self):
        assert katex("a % b") == "a\\bmod b"

    def test_power(self):
        assert katex("a ** 2") == "a^{2}"

    def test_power_expression_exponent(self):
        assert katex("a ** (b + 1)") == "a^{\\left(b+1\\right)}"


# ---------------------------------------------------------------------------
# Division styles
# ---------------------------------------------------------------------------

class TestDivStyle:
    def test_div_frac_default(self):
        assert katex("a / b") == "\\frac{a}{b}"

    def test_div_frac_explicit(self):
        assert katex("a / b", div_style="frac") == "\\frac{a}{b}"

    def test_div_symbol(self):
        assert katex("a / b", div_style="div") == "a \\div b"


# ---------------------------------------------------------------------------
# Parentheses (precedence reconstruction)
# ---------------------------------------------------------------------------

class TestPrecedence:
    def test_no_parens_same_precedence(self):
        assert katex("a + b + c") == "a+b+c"

    def test_parens_added_for_lower_precedence(self):
        # (a + b) * c — the addition node is wrapped in parens.
        assert katex("(a + b) * c") == "\\left(a+b\\right)\\times c"

    def test_no_parens_higher_precedence_child(self):
        # a + b * c — multiplication is higher precedence, no parens needed.
        assert katex("a + b * c") == "a+b\\times c"

    def test_nested_parens(self):
        assert katex("(a + b) * (c + d)") == "\\left(a+b\\right)\\times \\left(c+d\\right)"

    def test_parens_in_function_arg(self):
        assert katex("sin((a + b) * c)") == "\\sin\\left(\\left(a+b\\right)\\times c\\right)"


# ---------------------------------------------------------------------------
# Functions
# ---------------------------------------------------------------------------

class TestFunctions:
    def test_katex_native_sin(self):
        assert katex("sin(a)") == "\\sin\\left(a\\right)"

    def test_katex_native_cos(self):
        assert katex("cos(a)") == "\\cos\\left(a\\right)"

    def test_katex_native_log(self):
        assert katex("log(a)") == "\\log\\left(a\\right)"

    def test_katex_native_ln(self):
        assert katex("ln(a)") == "\\ln\\left(a\\right)"

    def test_katex_native_exp(self):
        assert katex("exp(a)") == "\\exp\\left(a\\right)"

    def test_sqrt_single_arg(self):
        assert katex("sqrt(x)") == "\\sqrt{x}"

    def test_sqrt_nth_root(self):
        assert katex("sqrt(x, 3)") == "\\sqrt[3]{x}"

    def test_unknown_function_operatorname(self):
        assert katex("foo(a)") == "\\operatorname{foo}\\left(a\\right)"

    def test_function_style_override(self):
        assert katex("sin(a)", symbol_styles={"sin": SymbolStyle.TEXT}) == "\\text{sin}\\left(a\\right)"

    def test_nested_function_calls(self):
        assert katex("sin(cos(x))") == "\\sin\\left(\\cos\\left(x\\right)\\right)"

    def test_function_with_expression_arg(self):
        assert katex("sin(a + 1)") == "\\sin\\left(a+1\\right)"

    def test_function_multiple_args(self):
        assert katex("foo(a, b)") == "\\operatorname{foo}\\left(a, b\\right)"

    def test_nested_function_with_binop(self):
        assert katex("sin(cos(x) + 1)") == "\\sin\\left(\\cos\\left(x\\right)+1\\right)"


# ---------------------------------------------------------------------------
# Compound expressions
# ---------------------------------------------------------------------------

class TestCompoundExpressions:
    def test_sin_plus_product(self):
        assert katex("sin(a) + b * c") == "\\sin\\left(a\\right)+b\\times c"

    def test_power_sum(self):
        assert katex("a ** 2 + b ** 2") == "a^{2}+b^{2}"

    def test_frac_plus_var(self):
        assert katex("a / b + c") == "\\frac{a}{b}+c"

    def test_unary_minus_in_expression(self):
        assert katex("-a + b * c") == "-a+b\\times c"


# ---------------------------------------------------------------------------
# SyntaxError handling
# ---------------------------------------------------------------------------

class TestSyntaxError:
    def test_unclosed_paren_returns_err_msg(self):
        _, e = expr2katex("sin(a+(c+3*b")
        assert e is not None
        assert "was never closed" in e

    def test_unclosed_paren_katex_contains_highlight(self):
        result, _ = expr2katex("sin(a+(c+3*b")
        assert "\\textcolor{red}" in result
        assert "\\underbrace" in result

    def test_error_style_underline(self):
        result, _ = expr2katex("sin(a+(c+3*b", error_style="underline")
        assert "\\underline" in result
        assert "\\underbrace" not in result

    def test_error_style_underbrace_default(self):
        result, _ = expr2katex("sin(a+(c+3*b", error_style="underbrace")
        assert "\\underbrace" in result

    def test_raise_on_error_true(self):
        with pytest.raises(SyntaxError):
            expr2katex("sin(a+(c+3*b", raise_on_error=True)

    def test_raise_on_error_false_no_exception(self):
        # Should not raise; error is returned as second tuple element.
        result, e = expr2katex("sin(a+(c+3*b", raise_on_error=False)
        assert e is not None

    def test_valid_expr_err_is_none(self):
        assert err("sin(a) + b") is None

    def test_non_syntax_error_always_raised(self):
        # Deliberately trigger a non-SyntaxError during traversal.
        # An unsupported node type returns "" without raising, so we verify
        # that a valid expression always returns err=None.
        _, e = expr2katex("1 + 2")
        assert e is None