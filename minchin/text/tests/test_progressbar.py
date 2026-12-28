from unittest.mock import Mock

import minchin.text as wmtext


def test_disabled_progressbar_tracks_progress_without_output(monkeypatch):
    size = Mock(side_effect=AssertionError("unexpected terminal query"))
    monkeypatch.setattr(wmtext, "get_terminal_size", size)
    write = Mock()
    bar = wmtext.progressbar(maximum=3, stream=write, disable=True)

    bar.update()
    assert bar.current == 1
    bar.update(3)
    assert bar.current == 3
    bar.reset()
    bar.maximum = 1
    bar.update()
    assert bar.current == 1
    write.assert_not_called()


def test_progressbar_displays_completion_by_default():
    output = []
    bar = wmtext.progressbar(maximum=1, stream=output.append)
    bar.update()
    assert len(output) == 1
    assert "1 / 1" in output[0]
