from unittest.mock import MagicMock, patch

import minchin.text as wmtext


def test_clock_on_right_long_text(capsys):
    """Regression: long text should not run the clock into it with no gap.

    See https://github.com/minchinweb/minchin.text/issues/10
    """
    mock_size = MagicMock()
    mock_size.columns = 80

    with patch.object(wmtext, "get_terminal_size", return_value=mock_size), patch(
        "minchin.text.time.strftime"
    ) as mock_strftime:
        mock_strftime.return_value = "12:34"
        wmtext.clock_on_right("y" * 90)

    output = capsys.readouterr().out.strip()
    # Output must end with ":MM" (the clock), and the char before it
    # should be a space, not more text characters.
    assert len(output) >= 6, "Output too short"
    assert (
        output[-5:].isdigit() or ":" in output[-5:]
    ), f"Not a clock at end: {output!r}"
    # The character just before the clock must be a space (the gap).
    gap = output[-len("12:34") - 1]
    assert gap == " ", f"No gap before clock, got {gap!r} in {output!r}"
