#!/usr/bin/python
# -*- coding: utf-8 -*-

"""
Minchin.Text

This is a helper file, containing formatting helps for creating command line
programs.
"""

from __future__ import division, print_function

from collections import namedtuple
from enum import Enum
import math
import os
import re
import sys
import time

import colorama

__title__ = "minchin.text"
__version__ = "7.1.0"
__description__ = "Python library for text formatting on the command line."
__author__ = "William Minchin"
__email__ = "w_minchin@hotmail.com"
__url__ = "https://github.com/MinchinWeb/minchin.text"
__license__ = "MIT License"


# Fix Python 2.x.
try:
    input = raw_input
except NameError:
    pass

# term colour control codes Matches ANSI SGR (Select Graphic Rendition)
# sequences: ESC [ params m This covers foreground/background colors (30-49,
# 90-107), text attributes (0-29), and combinations like "1;31" for bold red
ansi_control_codes = r"\x1b\[(?:[0-9]+;?)*m"
re_ansi_control_codes = re.compile(ansi_control_codes)

# The regex patterns are intended only to match web URLs -- http, https, and
# naked domains like "example.com".
# from https://gist.github.com/gruber/8891611
re_weburl = re.compile(
    r'(?i)\b((?:https?:(?:/{1,3}|[a-z0-9%])|[a-z0-9.\-]+[.](?:com|net|org|edu|gov|mil|aero|asia|biz|cat|coop|info|int|jobs|mobi|museum|name|post|pro|tel|travel|xxx|ac|ad|ae|af|ag|ai|al|am|an|ao|aq|ar|as|at|au|aw|ax|az|ba|bb|bd|be|bf|bg|bh|bi|bj|bm|bn|bo|br|bs|bt|bv|bw|by|bz|ca|cc|cd|cf|cg|ch|ci|ck|cl|cm|cn|co|cr|cs|cu|cv|cx|cy|cz|dd|de|dj|dk|dm|do|dz|ec|ee|eg|eh|er|es|et|eu|fi|fj|fk|fm|fo|fr|ga|gb|gd|ge|gf|gg|gh|gi|gl|gm|gn|gp|gq|gr|gs|gt|gu|gw|gy|hk|hm|hn|hr|ht|hu|id|ie|il|im|in|io|iq|ir|is|it|je|jm|jo|jp|ke|kg|kh|ki|km|kn|kp|kr|kw|ky|kz|la|lb|lc|li|lk|lr|ls|lt|lu|lv|ly|ma|mc|md|me|mg|mh|mk|ml|mm|mn|mo|mp|mq|mr|ms|mt|mu|mv|mw|mx|my|mz|na|nc|ne|nf|ng|ni|nl|no|np|nr|nu|nz|om|pa|pe|pf|pg|ph|pk|pl|pm|pn|pr|ps|pt|pw|py|qa|re|ro|rs|ru|rw|sa|sb|sc|sd|se|sg|sh|si|sj|Ja|sk|sl|sm|sn|so|sr|ss|st|su|sv|sx|sy|sz|tc|td|tf|tg|th|tj|tk|tl|tm|tn|to|tp|tr|tt|tv|tw|tz|ua|ug|uk|us|uy|uz|va|vc|ve|vg|vi|vn|vu|wf|ws|ye|yt|yu|za|zm|zw)/)(?:[^\s()<>{}\[\]]+|\([^\s()]*?\([^\s()]+\)[^\s()]*?\)|\([^\s]+?\))+(?:\([^\s()]*?\([^\s()]+\)[^\s()]*?\)|\([^\s]+?\)|[^\s`!()\[\]{};:\'".,<>?«»“”‘’])|(?:(?<!@)[a-z0-9]+(?:[.\-][a-z0-9]+)*[.](?:com|net|org|edu|gov|mil|aero|asia|biz|cat|coop|info|int|jobs|mobi|museum|name|post|pro|tel|travel|xxx|ac|ad|ae|af|ag|ai|al|am|an|ao|aq|ar|as|at|au|aw|ax|az|ba|bb|bd|be|bf|bg|bh|bi|bj|bm|bn|bo|br|bs|bt|bv|bw|by|bz|ca|cc|cd|cf|cg|ch|ci|ck|cl|cm|cn|co|cr|cs|cu|cv|cx|cy|cz|dd|de|dj|dk|dm|do|dz|ec|ee|eg|eh|er|es|et|eu|fi|fj|fk|fm|fo|fr|ga|gb|gd|ge|gf|gg|gh|gi|gl|gm|gn|gp|gq|gr|gs|gt|gu|gw|gy|hk|hm|hn|hr|ht|hu|id|ie|il|im|in|io|iq|ir|is|it|je|jm|jo|jp|ke|kg|kh|ki|km|kn|kp|kr|kw|ky|kz|la|lb|lc|li|lk|lr|ls|lt|lu|lv|ly|ma|mc|md|me|mg|mh|mk|ml|mm|mn|mo|mp|mq|mr|ms|mt|mu|mv|mw|mx|my|mz|na|nc|ne|nf|ng|ni|nl|no|np|nr|nu|nz|om|pa|pe|pf|pg|ph|pk|pl|pm|pn|pr|ps|pt|pw|py|qa|re|ro|rs|ru|rw|sa|sb|sc|sd|se|sg|sh|si|sj|Ja|sk|sl|sm|sn|so|sr|ss|st|su|sv|sx|sy|sz|tc|td|tf|tg|th|tj|tk|tl|tm|tn|to|tp|tr|tt|tv|tw|tz|ua|ug|uk|us|uy|uz|va|vc|ve|vg|vi|vn|vu|wf|ws|ye|yt|yu|za|zm|zw)\b/?(?!@)))'
)

# The regex patterns is intended to match any URLs,
# including "mailto:foo@example.com", "x-whatever://foo", etc
re_allurl = re.compile(
    r'(?i)\b((?:[a-z][\w-]+:(?:/{1,3}|[a-z0-9%])|www\d{0,3}[.]|[a-z0-9.\-]+[.][a-z]{2,4}/)(?:[^\s()<>]+|\(([^\s()<>]+|(\([^\s()<>]+\)))*\))+(?:\(([^\s()<>]+|(\([^\s()<>]+\)))*\)|[^\s`!()\[\]{};:\'".,<>?«»“”‘’]))'
)

_vt_enabled = False


def _enable_windows_vt():
    """
    Old Windows consoles need virtual-terminal processing switched on for ANSI
    colours to work.

    Not entirely unlike what ``colorama.init()`` does.
    """
    global _vt_enabled

    # only run this once
    if _vt_enabled:  # noqa: SIM114
        return
    elif os.name != "nt":
        return

    _vt_enabled = True
    try:
        import ctypes

        kernel32 = ctypes.windll.kernel32
        for std in (-11, -12):  # stdout, stderr
            handle = kernel32.GetStdHandle(std)
            mode = ctypes.c_ulong()
            if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
                kernel32.SetConsoleMode(handle, mode.value | 0x0004)
    # colour is cosmetic; never fail because of it
    except Exception:  # noqa: BLE001, S110, W0718
        pass


def use_colour(file=sys.stdout):
    """
    Returns whether status lines should be coloured (or not).

    Environmental varaiables ``NO_COLOR`` always turns colour off;
    ``FORCE_COLOR`` always turns it on; otherwise, colour is only used when
    ``file`` (stdout by default) is a terminal.
    """

    if os.environ.get("NO_COLOR"):
        return False
    if os.environ.get("FORCE_COLOR"):
        return True

    return bool(getattr(file, "isatty", lambda: False)())


class Answers(Enum):
    """
    Possibles answers to queries.

    YES and ALL are "Truth-y", while NO, QUIT, and NONE are "False-y".
    """

    NO = 0
    YES = 1
    QUIT = 2
    ALL = 3
    NONE = 4

    def __bool__(self):
        if self.value in [0, 2, 4]:
            return False
        elif self.value in [1, 3]:
            return True


COLOUR_CYCLE = [
    colorama.Fore.RED,
    # orange
    colorama.Fore.YELLOW,
    colorama.Fore.GREEN,
    colorama.Fore.BLUE,
    colorama.Fore.CYAN,
    colorama.Fore.MAGENTA,
]


def length_no_ansi(mystring):
    """
    Takes a string, strips out the ANSI escape codes (used for colouring
    terminal output, etc.), and returns the length of the resulting string.
    """
    return len(drop_ansi_codes(mystring))


def drop_ansi_codes(mystring):
    """
    Takes a string, and drops all ANSI escape codes from it.
    """
    return re.sub(re_ansi_control_codes, "", mystring)


def centered(mystring, linewidth=None, fill=" "):
    """Takes a string, centres it, and pads it on both sides"""
    if linewidth is None:
        linewidth = get_terminal_size().columns - 1
    sides = (linewidth - length_no_ansi(mystring)) // 2
    extra = (linewidth - length_no_ansi(mystring)) % 2
    fill = fill[:1]
    sidestring = fill * sides
    extrastring = fill * extra
    newstring = sidestring + mystring + sidestring + extrastring
    return newstring


def clock_on_right(mystring):
    """Takes a string, and prints it with the time right aligned."""
    taken = length_no_ansi(mystring)
    clock = time.strftime("%I:%M", time.localtime())
    padding = max((get_terminal_size().columns - 1) - taken - 5, 1)
    print(mystring + " " * padding + clock)


def query_yes_no(question, default="yes"):
    """
    Ask a yes/no question via raw_input() and return their answer.

    "question" is a string that is presented to the user.
    "default" is the presumed answer if the user just hits <Enter>.
        It must be "yes" (the default), "no" or None (meaning
        an answer is required of the user).

    The return value is one of Answers.YES or Answers.NO.

    Copied (and modified) from
    http://stackoverflow.com/questions/3041986/python-command-line-yes-no-input
    """
    valid = {
        "yes": Answers.YES,
        "y": Answers.YES,
        "ye": Answers.YES,
        "no": Answers.NO,
        "n": Answers.NO,
    }
    if default is None:
        prompt = " [(y)es / (n)o] "
    elif default == "yes":
        prompt = " [(Y)es / (n)o] "
    elif default == "no":
        prompt = " [(y)es / (N)o] "
    else:
        raise ValueError("invalid default answer: '%s'" % default)  # noqa: UP031, C0209

    while True:
        sys.stdout.write(question + prompt)
        choice = input().lower()
        if default is not None and choice == "":
            return valid[default]
        elif choice in valid:
            return valid[choice]
        else:
            sys.stdout.write("Please respond with 'yes' or 'no' (or 'y' or 'n').\n")


def query_yes_no_all(question, default="yes"):
    """
    Ask a yes/no/all question via raw_input() and return their answer.

    "question" is a string that is presented to the user.
    "default" is the presumed answer if the user just hits <Enter>.
        It must be "yes" (the default), "no", "all" or None (meaning
        an answer is required of the user).

    Return value is one of Answers.YES, Answers.NO, or Answers.ALL.
    """
    valid = {
        "yes": Answers.YES,
        "y": Answers.YES,
        "ye": Answers.YES,
        "no": Answers.NO,
        "n": Answers.NO,
        "all": Answers.ALL,
        "a": Answers.ALL,
        "al": Answers.ALL,
    }
    if default is None:
        prompt = " [(y)es / (n)o / (a)ll] "
    elif default == "yes":
        prompt = " [(Y)es / (n)o / (a)ll] "
    elif default == "no":
        prompt = " [(y)es / (N)o / (a)ll] "
    elif default == "all":
        prompt = " [(y)es / (n)o / (A)ll] "
    else:
        raise ValueError("invalid default answer: '%s'" % default)  # noqa: UP031, C0209

    while True:
        sys.stdout.write(question + prompt)
        choice = input().lower()
        if default is not None and choice == "":
            return valid[default]
        elif choice in valid:
            return valid[choice]
        else:
            sys.stdout.write(
                "Please respond with 'yes', 'no', or 'all' (or 'y', 'n', or 'a').\n"
            )


def query_yes_no_all_none(question, default="yes"):
    """
    Ask a yes/no/all/none question via raw_input() and return their answer.

    "question" is a string that is presented to the user.
    "default" is the presumed answer if the user just hits <Enter>.
        It must be "yes" (the default), "no", "all", "none" (the string) or
        None (meaning an answer is required of the user).

    The return value is one of Answers.YES, Answers.NO, Answers.ALL or
        Answers.NONE.
    """
    valid = {
        "yes": Answers.YES,
        "y": Answers.YES,
        "ye": Answers.YES,
        "no": Answers.NO,
        "n": Answers.NO,
        "all": Answers.ALL,
        "a": Answers.ALL,
        "al": Answers.ALL,
        "none": Answers.NONE,
        "x": Answers.NONE,
        "non": Answers.NONE,
    }
    if default is None:
        prompt = " [(y)es / (n)o / (a)ll / none (x)] "
    elif default == "yes":
        prompt = " [(Y)es / (n)o / (a)ll / none (x)] "
    elif default == "no":
        prompt = " [(y)es / (N)o / (a)ll / none (x)] "
    elif default == "all":
        prompt = " [(y)es / (n)o / (A)ll / none (x)] "
    elif default == "none":
        prompt = " [(y)es / (n)o / (a)ll / none (X)] "
    else:
        raise ValueError("invalid default answer: '%s'" % default)  # noqa: UP031, C0209

    while True:
        sys.stdout.write(question + prompt)
        choice = input().lower()
        if default is not None and choice == "":
            return valid[default]
        elif choice in valid:
            return valid[choice]
        else:
            sys.stdout.write(
                "Please respond with 'yes', 'no', 'all', or "
                "'none' (or 'y', 'n', 'a', or 'x').\n"
            )


def query_yes_quit(question, default="quit"):
    """
    Ask a yes/quit question via raw_input() and return their answer.

    "question" is a string that is presented to the user.
    "default" is the presumed answer if the user just hits <Enter>.
        It must be "yes" (the default), "quit" or None (meaning
        an answer is required of the user).

    The "answer" return value is one of "yes" or "quit".

    Modified from
    http://stackoverflow.com/questions/3041986/python-command-line-yes-no-input
    """
    valid = {
        "yes": Answers.YES,
        "y": Answers.YES,
        "ye": Answers.YES,
        "quit": Answers.QUIT,
        "q": Answers.QUIT,
    }
    if default is None:
        prompt = " [(y)es / (q)uit] "
    elif default == "yes":
        prompt = " [(Y)es / (q)uit] "
    elif default == "quit":
        prompt = " [(y)es / (Q)uit] "
    else:
        raise ValueError("invalid default answer: '%s'" % default)  # noqa: UP031, C0209

    while True:
        sys.stdout.write(question + prompt)
        choice = input().lower()
        if default is not None and choice == "":
            return valid[default]
        elif choice in valid:
            return valid[choice]
        else:
            sys.stdout.write("Please respond with 'yes' or 'quit' (or 'y' or 'q').\n")


def wait(sec):
    """
    Prints a timer with the format 0:00 to the console,
    and then clears the line when the timer is done
    """
    while sec > 0:
        sys.stdout.write(
            "\r" + str(sec // 60).zfill(1) + ":" + str(sec % 60).zfill(2) + "     "
        )
        sec -= 1
        time.sleep(1)
        sys.stdout.write("\r" + "           " + "\r")


def title(text):
    if use_colour():
        _enable_windows_vt()

        print(
            colorama.Style.BRIGHT
            + colorama.Fore.YELLOW
            + colorama.Back.BLUE
            + centered(text)
            + colorama.Style.RESET_ALL
        )
    else:
        print(centered(text))


def subtitle(text):
    if use_colour():
        _enable_windows_vt()

        print(colorama.Style.BRIGHT + centered(text) + colorama.Style.RESET_ALL)
    else:
        print(centered(text))


def rainbow_print(text, offset=0):
    if use_colour():
        _enable_windows_vt()

        new_text = ""
        cycle_length = len(COLOUR_CYCLE)
        for i in range(len(text)):
            color_code = COLOUR_CYCLE[(i + offset) % cycle_length]
            new_text = new_text + color_code + text[i]
        new_text = new_text + colorama.Style.RESET_ALL
        print(new_text)
    else:
        print(text)


class progressbar(object):
    """Set disable=True to track progress without querying or writing to a terminal."""

    # current = 0
    # maximum = 100
    # bar_color = colorama.Fore.GREEN
    reset_color = colorama.Style.RESET_ALL
    length = None
    last_time = 0
    # time_interval = 0.1  # in seconds
    # stream = sys.stdout.write

    def __init__(
        self,
        current=0,
        maximum=100,
        bar_color=colorama.Fore.GREEN,
        time_interval=0.1,
        stream=sys.stdout.write,
        disable=False,
    ):
        self.disable = disable
        self.current = max(min(current, maximum), 0)
        self.maximum = maximum
        self.color = bar_color
        self.length = self._calc_length()
        self.time_interval = time_interval
        self.stream = stream

    @property
    def maximum(self):
        return self._maximum

    @maximum.setter
    def maximum(self, value):
        # something slightly above zero
        self._maximum = max(max(self.current, value), 0.000001)
        self._calc_length()

    def _calc_length(self):
        if self.disable:
            return
        self.length = (get_terminal_size().columns - 1) - (
            len(f"{self.maximum:,}") * 2 + 6 + 1
        )

    def update(self, currently=None, ignore_interval=False):
        # print(
        #     currently,
        #     ignore_interval,
        #     self.last_time,
        #     (time.time() - self.last_time),
        #     ((time.time() - self.last_time) > self.time_interval),
        # )
        # update counter
        if currently is None:
            self.current += 1
        else:
            self.current = max(currently, 0)

        if self.disable:
            return

        # update counter only if enough time has passed
        if (
            (self.current == self.maximum)
            or not ignore_interval
            and ((time.time() - self.last_time) > self.time_interval)
        ):

            if self.length is None:
                self._calc_length()
            filled = float(self.current) / float(self.maximum) * float(self.length)
            filled = min(int(filled), self.length)
            if filled == self.length:
                filled_str = "=" * filled
            elif filled > 0:
                filled_str = "=" * (filled - 1) + ">"
            else:
                filled_str = ""
            unfilled = self.length - filled
            my_string = (
                "["
                + self.color
                + filled_str
                + " " * unfilled
                + self.reset_color
                + "] "
                + f"{self.current:,}".rjust(len(f"{self.maximum:,}"))
                + " / "
                + f"{self.maximum:,}"
            )
            self.stream("\r" + my_string + "\r")
            self.last_time = time.time()

    def reset(self):
        self.current = 0


def version_number_str(major, minor=0, patch=0, prerelease=None, build=None):
    """
    Takes the parts of a semantic version number, and returns a nicely
    formatted string.
    """
    version = str(major) + "." + str(minor) + "." + str(patch)
    if prerelease:
        if prerelease.startswith("-"):
            version = version + prerelease
        else:
            version = version + "-" + str(prerelease)
    if build:
        if build.startswith("+"):
            version = version + build
        else:
            version = version + "+" + str(build)
    return version


def get_terminal_size():
    """
    Returns terminal dimensions.

    :return: Returns ``(width, height)``.  If there's no terminal
             to be found, we'll just return ``(80, 24)``.
    """
    try:
        # shutil.get_terminal_size was added to the standard
        # library in Python 3.3
        try:
            from shutil import (
                get_terminal_size as _get_terminal_size,  # pylint: disable=no-name-in-module
            )
        except ImportError:
            from backports.shutil_get_terminal_size import (
                get_terminal_size as _get_terminal_size,  # pylint: disable=import-error
            )

        sz = _get_terminal_size()
    except ValueError:
        """
        This can result from the 'underlying buffer being detached', which
        occurs during running the unittest on Windows (but not on Linux?)
        """
        terminal_size = namedtuple("Terminal_Size", "columns lines")
        sz = terminal_size(80, 24)

    return sz


def print_cols(obj, cols=None, gap=4, indent=0):
    """
    Print a given list in evenly-spaced columns.

    obj (list):
        list of objects to print
    cols (int or None):
        how many columns to print. Select 'None' as the "auto" option.
    gap (int):
        how many spaces to have between columns
    indent (int):
        how many extra spaces to pad the left side of each line
    """

    obj_str = [str(x) for x in obj]
    max_len = max([len(x) for x in obj_str])
    if cols is None:
        line_width = get_terminal_size().columns
        printing_width = line_width - indent - 1
        cols = math.floor((printing_width + gap) / (max_len + gap))
    items_in_col = math.ceil(len(obj_str) / cols)

    if indent:
        indent_str = " " * indent
    else:
        indent_str = ""
    if gap:
        gap_str = " " * gap
    else:
        gap_str = ""

    for i in range(items_in_col):
        print(indent_str, end="")
        for j in range(cols):
            try:
                print(obj_str[i + j * items_in_col].rjust(max_len, " "), end="")
            except IndexError:
                break
            # don't print "gap_str" after last item
            if j < (cols - 1):
                print(gap_str, end="")
        print("")  # newline


LOG_COLOURS = {
    "GOOD": colorama.Fore.GREEN,
    "WARN": colorama.Fore.YELLOW,
    "ERROR": colorama.Fore.RED,
    "INFO": colorama.Fore.CYAN,
}


def _status_line(name, code, message, indent=0, file=None):
    """
    Print ``message`` behind a status line prefix for ``name``.

    Default for ``file`` is effectivly ``sys.stdout`` (standard output).
    """

    if file is None:
        file = sys.stdout

    if use_colour(file):
        _enable_windows_vt()

        OPENING_COLOUR = LOG_COLOURS[name]
        CLOSING_COLOUR = colorama.Style.RESET_ALL
    else:
        OPENING_COLOUR = ""
        CLOSING_COLOUR = ""

    INDENT: str = " " * 4 * indent

    print(f"{INDENT}[{OPENING_COLOUR}{code}{CLOSING_COLOUR}] {message}", file=file)


def info(message, code="INFO", indent=0, file=None):
    """Print an informational status line: ``[INFO] message``."""
    _status_line("INFO", code, message, indent, file)


def good(message, code="GOOD", indent=0, file=None):
    """Print a success status line: ``[GOOD] message``."""
    _status_line("GOOD", code, message, indent, file)


def warn(message, code="WARN", indent=0, file=None):
    """Print a warning status line: ``[WARN] message``."""
    _status_line("WARN", code, message, indent, file)


def error(message, code="ERROR", indent=0, file=None):
    """Print an error status line: ``[ERROR] message``."""
    if file is None:
        file = sys.stderr
    _status_line("ERROR", code, message, indent, file)


# To-Do:
# * add a 'align-righted' function (text on right)
