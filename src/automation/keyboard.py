import pyautogui  # type: ignore[import-untyped]

KEY_MAP = {
    "enter": "enter",
    "return": "enter",
    "tab": "tab",
    "space": "space",
    "backspace": "backspace",
    "delete": "delete",
    "escape": "esc",
    "esc": "esc",
    "up": "up",
    "down": "down",
    "left": "left",
    "right": "right",
    "home": "home",
    "end": "end",
    "pageup": "pageup",
    "pagedown": "pagedown",
    "ctrl": "ctrl",
    "control": "ctrl",
    "alt": "alt",
    "shift": "shift",
    "win": "win",
    "windows": "win",
    "super": "win",
    "cmd": "win",
    "capslock": "capslock",
    "f1": "f1",
    "f2": "f2",
    "f3": "f3",
    "f4": "f4",
    "f5": "f5",
    "f6": "f6",
    "f7": "f7",
    "f8": "f8",
    "f9": "f9",
    "f10": "f10",
    "f11": "f11",
    "f12": "f12",
}


class KeyboardController:
    def press(self, key: str) -> bool:
        mapped = KEY_MAP.get(key.lower(), key)
        try:
            pyautogui.press(mapped)
            return True
        except Exception:
            return False

    def hotkey(self, *keys: str) -> bool:
        mapped = [KEY_MAP.get(k.lower(), k) for k in keys]
        try:
            pyautogui.hotkey(*mapped)
            return True
        except Exception:
            return False

    def type_text(self, text: str, interval: float = 0.02) -> bool:
        try:
            pyautogui.typewrite(text, interval=interval)
            return True
        except Exception:
            return False

    def hold(self, key: str) -> None:
        mapped = KEY_MAP.get(key.lower(), key)
        pyautogui.keyDown(mapped)

    def release(self, key: str) -> None:
        mapped = KEY_MAP.get(key.lower(), key)
        pyautogui.keyUp(mapped)

    def write_combination(self, combination: str) -> bool:
        parts = combination.split("+")
        return self.hotkey(*parts)

    def copy(self) -> bool:
        return self.hotkey("ctrl", "c")

    def paste(self) -> bool:
        return self.hotkey("ctrl", "v")

    def cut(self) -> bool:
        return self.hotkey("ctrl", "x")

    def select_all(self) -> bool:
        return self.hotkey("ctrl", "a")

    def undo(self) -> bool:
        return self.hotkey("ctrl", "z")

    def redo(self) -> bool:
        return self.hotkey("ctrl", "y")

    def save(self) -> bool:
        return self.hotkey("ctrl", "s")

    def find(self) -> bool:
        return self.hotkey("ctrl", "f")
