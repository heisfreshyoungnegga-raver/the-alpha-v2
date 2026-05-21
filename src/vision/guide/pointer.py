import time
import tkinter as tk
from typing import Any


class BezierPointer:
    def __init__(self, color: str = "#00FF00", duration_ms: int = 300) -> None:
        self._color = color
        self._duration = duration_ms / 1000.0
        self._window: tk.Tk | tk.Toplevel | None = None
        self._canvas: tk.Canvas | None = None
        self._circle_id: int | None = None

    def animate_to(self, start_x: int, start_y: int, end_x: int, end_y: int) -> None:
        if self._window:
            self.hide()
        root = tk.Tk()
        root.overrideredirect(True)
        root.attributes("-topmost", True)
        root.attributes("-transparentcolor", "black")
        root.attributes("-alpha", 0.8)
        screen_width = root.winfo_screenwidth()
        screen_height = root.winfo_screenheight()
        root.geometry(f"{screen_width}x{screen_height}+0+0")

        self._canvas = tk.Canvas(
            root, width=screen_width, height=screen_height, highlightthickness=0, bg="black"
        )
        self._canvas.pack()

        def on_click(_event: Any) -> None:
            root.destroy()

        self._canvas.bind("<Button-1>", on_click)

        cx = (start_x + end_x) / 2
        cy = min(start_y, end_y) - 50

        def animate_frame(t: float) -> None:
            if not self._canvas:
                return
            if self._circle_id:
                self._canvas.delete(self._circle_id)
            t = max(0, min(1, t))
            t_sq = t * t
            mt = 1 - t
            mt_sq = mt * mt
            x = mt_sq * start_x + 2 * mt * t * cx + t_sq * end_x
            y = mt_sq * start_y + 2 * mt * t * cy + t_sq * end_y
            r = 15 - t * 5
            self._circle_id = self._canvas.create_oval(
                x - r,
                y - r,
                x + r,
                y + r,
                outline=self._color,
                width=3,
                fill="",
            )
            self._canvas.update()

        frames = 30
        for i in range(frames + 1):
            animate_frame(i / frames)
            time.sleep(self._duration / frames)

        if self._circle_id:
            self._canvas.delete(self._circle_id)
        self._circle_id = self._canvas.create_oval(
            end_x - 10,
            end_y - 10,
            end_x + 10,
            end_y + 10,
            outline=self._color,
            width=3,
            fill=self._color,
        )

        self._window = root
        root.after(2000, root.destroy)
        root.mainloop()

    def hide(self) -> None:
        if self._window:
            try:
                self._window.quit()
                self._window.destroy()
            except Exception:
                pass
            self._window = None
            self._circle_id = None
