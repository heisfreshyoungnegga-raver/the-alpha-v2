import threading
import tkinter as tk
from typing import Any


class GuideOverlay:
    def __init__(self, color: str = "#00FF00") -> None:
        self._color = color
        self._window: tk.Tk | tk.Toplevel | None = None
        self._canvas: tk.Canvas | None = None
        self._rect_ids: list[int] = []
        self._running = False
        self._thread: threading.Thread | None = None

    def show(self, elements: list[dict[str, Any]]) -> None:
        if self._running:
            self.hide()
        self._running = True
        self._thread = threading.Thread(target=self._run_overlay, args=(elements,), daemon=True)
        self._thread.start()

    def _run_overlay(self, elements: list[dict[str, Any]]) -> None:
        root = tk.Tk()
        root.overrideredirect(True)
        root.attributes("-topmost", True)
        root.attributes("-transparentcolor", "black")
        root.attributes("-alpha", 0.5)
        screen_width = root.winfo_screenwidth()
        screen_height = root.winfo_screenheight()
        root.geometry(f"{screen_width}x{screen_height}+0+0")

        self._canvas = tk.Canvas(
            root, width=screen_width, height=screen_height, highlightthickness=0, bg="black"
        )
        self._canvas.pack()

        for el in elements:
            bbox = el.get("bbox")
            if bbox and len(bbox) == 4:
                rect = self._canvas.create_rectangle(
                    bbox[0],
                    bbox[1],
                    bbox[2],
                    bbox[3],
                    outline=self._color,
                    width=2,
                    fill="",
                )
                self._rect_ids.append(rect)

        def on_click(_event: Any) -> None:
            self.hide()
            root.destroy()

        self._canvas.bind("<Button-1>", on_click)

        self._window = root
        root.mainloop()
        self._running = False

    def highlight_element(self, bbox: list[int]) -> None:
        if self._canvas:
            x1, y1, x2, y2 = bbox
            rect = self._canvas.create_rectangle(
                x1,
                y1,
                x2,
                y2,
                outline=self._color,
                width=3,
                fill="",
            )
            self._rect_ids.append(rect)
            self._canvas.after(2000, lambda: self._canvas.delete(rect))  # type: ignore[union-attr]

    def hide(self) -> None:
        if self._window:
            try:
                self._window.quit()
                self._window.destroy()
            except Exception:
                pass
            self._window = None
        self._rect_ids.clear()
        self._running = False

    def clear(self) -> None:
        if self._canvas:
            for rid in self._rect_ids:
                self._canvas.delete(rid)
            self._rect_ids.clear()
