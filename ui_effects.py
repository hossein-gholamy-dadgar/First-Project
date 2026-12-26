"""Animation helpers and small animated Tkinter widgets.

Animations use Tk's event loop only. They are cancelled safely when widgets
are rebuilt, destroyed, or when another animation reuses the same key.
"""
from __future__ import annotations

import time
import tkinter as tk
from typing import Any, Callable

_FRAME_MS = 15


def mix(color_a: str, color_b: str, amount: float) -> str:
    """Blend two #RRGGBB colors, clamping the blend amount to 0..1."""
    if not isinstance(color_a, str) or not isinstance(color_b, str):
        raise TypeError("colors must be strings")
    if (len(color_a) != 7 or len(color_b) != 7
            or not color_a.startswith("#") or not color_b.startswith("#")):
        raise ValueError("colors must use #RRGGBB format")
    try:
        a = tuple(int(color_a[i:i + 2], 16) for i in (1, 3, 5))
        b = tuple(int(color_b[i:i + 2], 16) for i in (1, 3, 5))
        amount = max(0.0, min(1.0, float(amount)))
    except (TypeError, ValueError) as exc:
        raise ValueError("invalid color or blend amount") from exc
    values = tuple(round(x + (y - x) * amount) for x, y in zip(a, b))
    return "#{:02x}{:02x}{:02x}".format(*values)


def _exists(widget: Any) -> bool:
    try:
        return bool(widget.winfo_exists())
    except (AttributeError, tk.TclError):
        return False


def _cancel_jobs(widget: Any) -> None:
    jobs = getattr(widget, "_animation_jobs", {})
    try:
        root = widget._root()
    except (AttributeError, tk.TclError):
        jobs.clear()
        return
    for job_id in list(jobs.values()):
        try:
            root.after_cancel(job_id)
        except tk.TclError:
            pass
    jobs.clear()


def animate(widget: Any, key: str, ms: int | float,
            step: Callable[[float], Any], done: Callable[[], Any] | None = None):
    """Run an eased animation from 0 to 1; reuse of a key replaces its old job."""
    if not callable(step):
        raise TypeError("step must be callable")
    if done is not None and not callable(done):
        raise TypeError("done must be callable or None")
    if not isinstance(key, str) or not key:
        raise ValueError("animation key must be a non-empty string")
    if not _exists(widget):
        return None
    try:
        root = widget._root()
    except (AttributeError, tk.TclError):
        return None

    jobs = widget.__dict__.setdefault("_animation_jobs", {})
    old_job = jobs.pop(key, None)
    if old_job is not None:
        try:
            root.after_cancel(old_job)
        except tk.TclError:
            pass
    try:
        duration = max(0.0, float(ms))
    except (TypeError, ValueError) as exc:
        raise ValueError("animation duration must be non-negative") from exc

    if duration == 0:
        step(1.0)
        if done is not None:
            done()
        return None

    started = time.perf_counter()

    def tick():
        if not _exists(widget):
            jobs.pop(key, None)
            return
        progress = min(1.0, max(0.0,
            (time.perf_counter() - started) * 1000.0 / duration))
        eased = 1.0 - (1.0 - progress) ** 3
        try:
            keep_running = step(eased)
        except Exception:
            jobs.pop(key, None)
            raise
        if keep_running is False or progress >= 1.0:
            jobs.pop(key, None)
            if done is not None:
                done()
            return
        try:
            jobs[key] = root.after(_FRAME_MS, tick)
        except tk.TclError:
            jobs.pop(key, None)

    try:
        tick()
    except tk.TclError:
        jobs.pop(key, None)
        return None
    return jobs.get(key)


def fade(window: tk.Misc, start: float, end: float, ms: int = 220,
         done: Callable[[], Any] | None = None):
    """Fade a window, falling back immediately if alpha is unsupported."""
    start = max(0.0, min(1.0, float(start)))
    end = max(0.0, min(1.0, float(end)))
    try:
        window.attributes("-alpha", start)
    except tk.TclError:
        if done is not None:
            done()
        return None

    def update(amount: float):
        try:
            window.attributes("-alpha", start + (end - start) * amount)
            return True
        except tk.TclError:
            return False

    return animate(window, "fade", ms, update, done)


def hover(button: tk.Button, normal: str, active: str) -> None:
    """Interpolate a button's background color on pointer enter/leave."""
    def go(target: str):
        try:
            current = button.cget("bg")
        except tk.TclError:
            return

        def update(amount: float):
            color = mix(current, target, amount)
            button.configure(bg=color, activebackground=color)

        animate(button, "hover", 160, update)

    button.bind("<Enter>", lambda _event: go(active), add="+")
    button.bind("<Leave>", lambda _event: go(normal), add="+")


def toast(root: tk.Misc, text: str, colors: dict[str, str]) -> None:
    """Show a short notification sliding up from the bottom of the window."""
    old_timer = getattr(root, "_toast_dismiss_job", None)
    if old_timer is not None:
        try:
            root.after_cancel(old_timer)
        except tk.TclError:
            pass
        root._toast_dismiss_job = None

    old = getattr(root, "_toast", None)
    if old is not None and _exists(old):
        _cancel_jobs(old)
        old.destroy()

    box = tk.Label(root, text=text, bg=colors["accent"], fg=colors["on_accent"],
                   padx=22, pady=9, font=("Segoe UI", 10, "bold"))
    root._toast = box

    def move(y_start: int, y_end: int, callback=None):
        def update(amount: float):
            y = round(y_start + (y_end - y_start) * amount)
            box.place(relx=0.5, rely=1.0, anchor="n", y=y)
        animate(box, "toast-position", 260, update, callback)

    def leave():
        if _exists(box):
            move(-120, 0, box.destroy)

    def schedule_leave():
        if _exists(box):
            try:
                root._toast_dismiss_job = root.after(1400, leave)
            except tk.TclError:
                root._toast_dismiss_job = None

    move(0, -120, schedule_leave)


def pill(canvas: tk.Canvas, x1: float, y1: float,
         x2: float, y2: float, **kwargs: Any) -> int:
    """Draw a rounded pill as a smooth canvas polygon."""
    if x2 <= x1 or y2 <= y1:
        raise ValueError("pill must have positive width and height")
    radius = (y2 - y1) / 2
    points = (
        x1 + radius, y1, x1 + radius, y1, x2 - radius, y1,
        x2 - radius, y1, x2, y1, x2, y1 + radius,
        x2, y2 - radius, x2, y2, x2 - radius, y2,
        x2 - radius, y2, x1 + radius, y2, x1 + radius, y2,
        x1, y2, x1, y2 - radius, x1, y1 + radius, x1, y1,
    )
    return canvas.create_polygon(points, smooth=True, **kwargs)


def watch(widget: tk.Misc, variable: tk.Variable,
          callback: Callable[[], Any]) -> None:
    """Trace a variable and remove the trace when the owning widget is destroyed."""
    trace_id = variable.trace_add("write", lambda *_args: callback())

    def cleanup(event):
        if event.widget is not widget:
            return
        try:
            variable.trace_remove("write", trace_id)
        except tk.TclError:
            pass

    widget.bind("<Destroy>", cleanup, add="+")


class Tabs(tk.Canvas):
    """Right-to-left tab selector with a sliding active indicator."""
    W, H = 150, 40

    def __init__(self, parent, items, variable, command, colors):
        if not items:
            raise ValueError("Tabs requires at least one item")
        super().__init__(parent, width=self.W * len(items), height=self.H,
                         bg=parent["bg"], highlightthickness=0, cursor="hand2")
        self.c, self.variable = colors, variable
        self.values = [value for value, _label in items][::-1]
        if variable.get() not in self.values:
            variable.set(self.values[0])
        pill(self, 0, 0, self.W * len(items), self.H, fill=colors["soft"])
        self.x = self.target()
        self.mark = pill(self, 0, 4, self.W - 8, self.H - 4,
                         fill=colors["accent"])
        self.moveto(self.mark, self.x, 4)
        titles = dict(items)
        self.texts = [
            self.create_text(self.W * index + self.W / 2, self.H / 2,
                             text=titles[value], font=("Segoe UI", 10))
            for index, value in enumerate(self.values)
        ]
        self.paint()

        def click(event):
            index = max(0, min(int(event.x // self.W), len(self.values) - 1))
            variable.set(self.values[index])
            command()
            return "break"

        self.bind("<Button-1>", click)
        watch(self, variable, self.slide)

    def target(self):
        return self.values.index(self.variable.get()) * self.W + 4

    def paint(self):
        for value, item in zip(self.values, self.texts):
            selected = value == self.variable.get()
            self.itemconfig(item, fill=self.c["on_accent" if selected else "text"])

    def slide(self):
        start, end = self.x, self.target()
        self.paint()
        if start == end:
            return

        def update(amount):
            self.x = start + (end - start) * amount
            self.moveto(self.mark, self.x, 4)

        animate(self, "slide", 280, update)


class Switch(tk.Frame):
    """Animated on/off switch backed by a Tk BooleanVar."""

    def __init__(self, parent, text, variable, command, colors):
        super().__init__(parent, bg=parent["bg"], cursor="hand2")
        self.c, self.variable = colors, variable
        self.canvas = tk.Canvas(self, width=44, height=24, bg=parent["bg"],
                                highlightthickness=0, cursor="hand2")
        self.canvas.pack(side="right")
        self.label = tk.Label(self, text=text, bg=parent["bg"],
                              fg=colors["text"], font=("Segoe UI", 10),
                              cursor="hand2")
        self.label.pack(side="right", padx=6)
        self.track = pill(self.canvas, 0, 2, 44, 22)
        self.knob = self.canvas.create_oval(0, 0, 0, 0,
                                            fill="#ffffff", outline="")
        self.pos = float(bool(variable.get()))
        self.draw(self.pos)

        def click(_event):
            variable.set(not bool(variable.get()))
            command()
            return "break"

        self.canvas.bind("<Button-1>", click)
        self.label.bind("<Button-1>", click)
        watch(self, variable, self.slide)

    def draw(self, position):
        self.pos = max(0.0, min(1.0, float(position)))
        self.canvas.itemconfig(
            self.track, fill=mix(self.c["border"], self.c["accent"], self.pos))
        self.canvas.coords(self.knob, 4 + 20 * self.pos, 4,
                           20 + 20 * self.pos, 20)

    def slide(self):
        start, end = self.pos, float(bool(self.variable.get()))
        if start == end:
            return
        animate(self, "slide", 200,
                lambda amount: self.draw(start + (end - start) * amount))
