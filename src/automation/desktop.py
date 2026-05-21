import pyautogui  # type: ignore[import-untyped]


class DesktopController:
    def __init__(self, default_delay_ms: int = 500) -> None:
        self._delay = default_delay_ms / 1000.0
        pyautogui.PAUSE = self._delay
        pyautogui.FAILSAFE = True

    def click(self, x: int, y: int, button: str = "left", clicks: int = 1) -> bool:
        try:
            pyautogui.click(x, y, button=button, clicks=clicks)
            return True
        except pyautogui.FailSafeException:
            return False

    def click_current(self, button: str = "left") -> bool:
        try:
            pyautogui.click(button=button)
            return True
        except pyautogui.FailSafeException:
            return False

    def double_click(self, x: int, y: int) -> bool:
        return self.click(x, y, clicks=2)

    def right_click(self, x: int, y: int) -> bool:
        return self.click(x, y, button="right")

    def move_to(self, x: int, y: int, duration: float = 0.3) -> bool:
        try:
            pyautogui.moveTo(x, y, duration=duration)
            return True
        except pyautogui.FailSafeException:
            return False

    def drag(self, x1: int, y1: int, x2: int, y2: int, duration: float = 0.5) -> bool:
        try:
            pyautogui.moveTo(x1, y1)
            pyautogui.drag(x2 - x1, y2 - y1, duration=duration)
            return True
        except pyautogui.FailSafeException:
            return False

    def type_text(self, text: str, interval: float = 0.02) -> bool:
        try:
            pyautogui.typewrite(text, interval=interval)
            return True
        except Exception:
            return False

    def press_key(self, key: str) -> bool:
        try:
            pyautogui.press(key)
            return True
        except Exception:
            return False

    def hotkey(self, *keys: str) -> bool:
        try:
            pyautogui.hotkey(*keys)
            return True
        except Exception:
            return False

    def scroll(self, amount: int = 1) -> bool:
        try:
            pyautogui.scroll(amount)
            return True
        except Exception:
            return False

    def get_position(self) -> tuple[int, int]:
        return pyautogui.position()  # type: ignore[no-any-return]

    def screenshot(self, filename: str = "screenshot.png") -> str:
        pyautogui.screenshot(filename)
        return filename

    def get_screen_size(self) -> tuple[int, int]:
        return pyautogui.size()  # type: ignore[no-any-return]

    def locate_on_screen(
        self, image_path: str, confidence: float = 0.8
    ) -> tuple[int, int, int, int] | None:
        try:
            result = pyautogui.locateOnScreen(image_path, confidence=confidence)
            return result  # type: ignore[no-any-return]
        except Exception:
            return None
