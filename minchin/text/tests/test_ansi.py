"""Tests for ANSI code handling in `minchin.text`."""

from minchin import text as wmtext


def test_ansi_control_codes_constant():
    """The constant ``ansi_control_codes`` is a string regex pattern."""
    assert isinstance(wmtext.ansi_control_codes, str)
    assert "\\x1b\\[" in wmtext.ansi_control_codes


def test_drop_ansi_codes():
    """``drop_ansi_codes()`` strips ANSI escape codes from a string."""
    colored = "\x1b[31mHello\x1b[0m"
    assert wmtext.drop_ansi_codes(colored) == "Hello"
    assert wmtext.drop_ansi_codes("plain text") == "plain text"
    assert wmtext.drop_ansi_codes("") == ""


def test_drop_ansi_codes_comprehensive():
    """``drop_ansi_codes()`` handles all common ANSI SGR codes."""
    # Bright/high intensity foreground colors (90-97)
    assert wmtext.drop_ansi_codes("\x1b[91mRed\x1b[0m") == "Red"
    assert wmtext.drop_ansi_codes("\x1b[92mGreen\x1b[0m") == "Green"

    # Bright/high intensity background colors (100-107)
    assert wmtext.drop_ansi_codes("\x1b[101mRed\x1b[0m") == "Red"
    assert wmtext.drop_ansi_codes("\x1b[102mGreen\x1b[0m") == "Green"

    # Text attributes (0-29)
    assert wmtext.drop_ansi_codes("\x1b[1mBold\x1b[22m") == "Bold"  # bold
    assert wmtext.drop_ansi_codes("\x1b[2mDim\x1b[22m") == "Dim"  # dim
    assert wmtext.drop_ansi_codes("\x1b[3mItalic\x1b[23m") == "Italic"  # italic
    assert (
        wmtext.drop_ansi_codes("\x1b[4mUnderline\x1b[24m") == "Underline"
    )  # underline

    # Combined attributes (multiple parameters)
    assert wmtext.drop_ansi_codes("\x1b[1;31mBold Red\x1b[0m") == "Bold Red"
    assert wmtext.drop_ansi_codes("\x1b[1;32;41mGreen on Red\x1b[0m") == "Green on Red"

    # Default colors (39, 49) and empty reset
    assert wmtext.drop_ansi_codes("\x1b[39;49mDefault\x1b[m") == "Default"


def test_length_no_ansi():
    """``length_no_ansi()`` returns the length without counting ANSI codes."""
    colored = "\x1b[31mHello\x1b[0m"
    assert wmtext.length_no_ansi(colored) == 5
    assert wmtext.length_no_ansi("plain text") == 10
    assert wmtext.length_no_ansi("") == 0


def test_length_no_ansi_comprehensive():
    """``length_no_ansi()`` works with all ANSI code types."""
    # Bright colors
    assert wmtext.length_no_ansi("\x1b[91mBright Red\x1b[0m") == 10

    # Background colors
    assert wmtext.length_no_ansi("\x1b[41;37mWhite on Red\x1b[0m") == 12

    # Multiple attributes
    assert wmtext.length_no_ansi("\x1b[1;4;31mBold Underlined Red\x1b[0m") == 19
