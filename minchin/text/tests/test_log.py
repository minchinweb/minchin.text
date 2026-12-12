"""Status lines in the Battlestation style: [GOOD] green, [WARN] yellow, [ERROR] red, [INFO] cyan; only the code is coloured."""

import io

import colorama
import pytest

import minchin.text as wmtext


@pytest.fixture(autouse=True)
def _no_forcing(monkeypatch):
    monkeypatch.delenv("FORCE_COLOR", raising=False)
    monkeypatch.delenv("NO_COLOR", raising=False)


def test_plain_when_not_a_terminal():
    buf = io.StringIO()
    wmtext.good("done", file=buf)
    wmtext.warn("look", indent=1, file=buf)
    wmtext.error("broke", file=buf)
    wmtext.info("fyi", file=buf)
    assert buf.getvalue() == "[GOOD] done\n    [WARN] look\n[ERROR] broke\n[INFO] fyi\n"


def test_codes_are_coloured(monkeypatch):
    monkeypatch.setenv("FORCE_COLOR", "1")
    buf = io.StringIO()
    wmtext.good("a", file=buf)
    wmtext.warn("b", file=buf)
    wmtext.error("c", file=buf)
    assert buf.getvalue() == (
        f"[{colorama.Fore.GREEN}GOOD{colorama.Style.RESET_ALL}] a\n"
        f"[{colorama.Fore.YELLOW}WARN{colorama.Style.RESET_ALL}] b\n"
        f"[{colorama.Fore.RED}ERROR{colorama.Style.RESET_ALL}] c\n"
    )


def test_no_color_wins(monkeypatch):
    monkeypatch.setenv("FORCE_COLOR", "1")
    monkeypatch.setenv("NO_COLOR", "1")
    buf = io.StringIO()
    wmtext.good("a", file=buf)
    assert buf.getvalue() == "[GOOD] a\n"


def test_default_file_is_stdout(capsys):
    wmtext.good("via stdout")
    captured = capsys.readouterr()
    assert captured.out == "[GOOD] via stdout\n"
    assert captured.err == ""


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
