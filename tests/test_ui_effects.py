import tkinter as tk

import pytest

import ui_effects


class FakeRoot:
    """Tiny deterministic replacement for Tk's after scheduler."""

    def __init__(self):
        self.pending = {}
        self.counter = 0

    def after(self, _delay, callback):
        self.counter += 1
        job_id = f"after#{self.counter}"
        self.pending[job_id] = callback
        return job_id

    def after_cancel(self, job_id):
        if job_id not in self.pending:
            raise tk.TclError(f'event "{job_id}" does not exist')
        del self.pending[job_id]

    def run_next(self):
        job_id, callback = next(iter(self.pending.items()))
        del self.pending[job_id]
        callback()


class FakeWidget:
    def __init__(self, root):
        self.root = root
        self.alive = True

    def _root(self):
        return self.root

    def winfo_exists(self):
        return int(self.alive)


def test_mix_interpolates_and_clamps_amount():
    assert ui_effects.mix("#000000", "#ffffff", 0.5) == "#808080"
    assert ui_effects.mix("#000000", "#ffffff", -1) == "#000000"
    assert ui_effects.mix("#000000", "#ffffff", 2) == "#ffffff"


def test_mix_rejects_invalid_color():
    with pytest.raises(ValueError):
        ui_effects.mix("red", "#ffffff", 0.5)


def test_animate_zero_duration_completes_immediately():
    root = FakeRoot()
    widget = FakeWidget(root)
    frames, completed = [], []

    ui_effects.animate(
        widget, "instant", 0, frames.append, lambda: completed.append(True)
    )

    assert frames == [1.0]
    assert completed == [True]
    assert not root.pending
    assert not widget.__dict__.get("_animation_jobs")


def test_animate_cleans_completed_job_and_allows_key_reuse(monkeypatch):
    clock = [10.0]
    monkeypatch.setattr(ui_effects.time, "perf_counter", lambda: clock[0])
    root = FakeRoot()
    widget = FakeWidget(root)
    completed = []

    ui_effects.animate(
        widget, "fade", 100, lambda _amount: None,
        lambda: completed.append(True),
    )
    clock[0] += 0.2
    root.run_next()

    assert completed == [True]
    assert "fade" not in widget._animation_jobs

    # Previously, the completed after-ID stayed in the dictionary and
    # after_cancel raised TclError when this key was reused.
    ui_effects.animate(widget, "fade", 100, lambda _amount: None)
    assert "fade" in widget._animation_jobs


def test_animate_replaces_a_pending_animation(monkeypatch):
    clock = [0.0]
    monkeypatch.setattr(ui_effects.time, "perf_counter", lambda: clock[0])
    root = FakeRoot()
    widget = FakeWidget(root)
    first_frames, second_frames = [], []

    ui_effects.animate(widget, "same", 100, first_frames.append)
    assert len(root.pending) == 1
    ui_effects.animate(widget, "same", 100, second_frames.append)
    assert len(root.pending) == 1

    clock[0] += 0.2
    root.run_next()
    assert second_frames[-1] == 1.0
    assert "same" not in widget._animation_jobs


def test_animate_stops_after_widget_is_destroyed(monkeypatch):
    clock = [0.0]
    monkeypatch.setattr(ui_effects.time, "perf_counter", lambda: clock[0])
    root = FakeRoot()
    widget = FakeWidget(root)

    ui_effects.animate(widget, "move", 100, lambda _amount: None)
    widget.alive = False
    root.run_next()

    assert "move" not in widget._animation_jobs
    assert not root.pending


def test_animate_step_can_stop_early():
    root = FakeRoot()
    widget = FakeWidget(root)
    completed = []

    ui_effects.animate(
        widget, "stop", 100, lambda _amount: False,
        lambda: completed.append(True),
    )

    assert completed == [True]
    assert not root.pending
    assert "stop" not in widget._animation_jobs


def test_fade_falls_back_when_window_alpha_is_unsupported():
    class NoAlphaWindow(FakeWidget):
        def attributes(self, *_args):
            raise tk.TclError("-alpha is not supported")

    widget = NoAlphaWindow(FakeRoot())
    completed = []

    result = ui_effects.fade(
        widget, 0, 1, 200, lambda: completed.append(True)
    )

    assert result is None
    assert completed == [True]


def test_ui_modules_import_without_opening_a_window():
    import keyboard_layout_converter_gui

    assert callable(keyboard_layout_converter_gui.main)
