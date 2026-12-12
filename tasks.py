import invoke
from invoke.tasks import task

from minchin.releaser import make_release
from minchin.text import _enable_windows_vt
from minchin.text.visual_tests.printing import main as printing_main
from minchin.text.visual_tests.progressbar import main as progressbar_main


@task
def visual_test(ctx):
    _enable_windows_vt()

    printing_main()
    progressbar_main(screen_test=True)
