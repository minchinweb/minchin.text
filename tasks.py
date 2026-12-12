import invoke
from invoke.tasks import task

from minchin.releaser import make_release
from minchin.text import _enable_windows_vt
from minchin.text.visual_tests.printing import (
    test_centered,
    test_logging_helpers,
    test_print_cols,
    test_rainbow,
    test_titles,
)
from minchin.text.visual_tests.progressbar import test_progressbar


@task
def visual_test(ctx):
    _enable_windows_vt()

    test_titles()
    print()
    test_centered()
    print()
    test_rainbow()
    print()
    test_print_cols()
    print()
    test_logging_helpers()
    print()
    test_progressbar(screen_test=True)
