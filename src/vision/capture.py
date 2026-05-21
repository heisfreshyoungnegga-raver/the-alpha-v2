import mss
import numpy as np
from PIL import Image


class ScreenCapture:
    def __init__(self) -> None:
        self._sct = mss.mss()

    def capture_full(self) -> np.ndarray:
        monitor = self._sct.monitors[1]
        screenshot = self._sct.grab(monitor)
        img = Image.frombytes("RGB", screenshot.size, screenshot.rgb)
        return np.array(img)

    def capture_region(self, left: int, top: int, width: int, height: int) -> np.ndarray:
        monitor = {"left": left, "top": top, "width": width, "height": height}
        screenshot = self._sct.grab(monitor)
        img = Image.frombytes("RGB", screenshot.size, screenshot.rgb)
        return np.array(img)

    def capture_active_window(self) -> np.ndarray | None:
        try:
            import pygetwindow as gw  # type: ignore[import-untyped]

            window = gw.getActiveWindow()
            if window:
                left, top, right, bottom = window.left, window.top, window.right, window.bottom
                return self.capture_region(left, top, right - left, bottom - top)
        except Exception:
            pass
        return self.capture_full()

    def save_screenshot(self, path: str = "screenshot.png") -> str:
        img = self.capture_full()
        Image.fromarray(img).save(path)
        return path

    def get_screen_size(self) -> tuple[int, int]:
        monitor = self._sct.monitors[1]
        return monitor["width"], monitor["height"]

    def close(self) -> None:
        self._sct.close()
