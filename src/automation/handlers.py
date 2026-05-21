import platform
import subprocess
from typing import Any

from src.automation.browser import BrowserController
from src.automation.clipboard import ClipboardController
from src.automation.desktop import DesktopController
from src.automation.keyboard import KeyboardController
from src.automation.safety import SafetyChecker


class ActionHandlers:
    def __init__(self, config: Any) -> None:
        self._config = config
        self._desktop = DesktopController(default_delay_ms=config.default_delay_ms)
        self._browser = BrowserController(
            headless=config.browser.headless,
            default_timeout_ms=config.browser.default_timeout_ms,
            stealth=config.browser.stealth_mode,
        )
        self._keyboard = KeyboardController()
        self._clipboard = ClipboardController()
        self._safety = SafetyChecker()
        self._system = platform.system()

    async def handle_open_app(self, app_name: str) -> dict[str, Any]:
        app_name = app_name.lower()
        app_map = {
            "notepad": "notepad.exe",
            "calculator": "calc.exe",
            "cmd": "cmd.exe",
            "terminal": "cmd.exe",
            "powershell": "powershell.exe",
            "chrome": "chrome.exe",
            "firefox": "firefox.exe",
            "edge": "msedge.exe",
            "explorer": "explorer.exe",
            "settings": "ms-settings:",
            "word": "WINWORD.EXE",
            "excel": "EXCEL.EXE",
            "vscode": "code.exe",
            "spotify": "spotify.exe",
        }
        exe = app_map.get(app_name, app_name)
        try:
            if self._system == "Windows":
                subprocess.Popen(["start", exe], shell=True)
            elif self._system == "Darwin":
                subprocess.Popen(["open", "-a", app_name])
            else:
                subprocess.Popen([app_name])
            return {"success": True, "action": f"Opened {app_name}"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def handle_close_app(self, app_name: str) -> dict[str, Any]:
        app_name = app_name.lower()
        try:
            if self._system == "Windows":
                subprocess.run(
                    ["taskkill", "/f", "/im", f"{app_name}.exe"], capture_output=True, timeout=5
                )
            elif self._system == "Darwin":
                subprocess.run(["pkill", "-f", app_name], capture_output=True, timeout=5)
            else:
                subprocess.run(["pkill", "-f", app_name], capture_output=True, timeout=5)
            return {"success": True, "action": f"Closed {app_name}"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def handle_click(self, target: str = "") -> dict[str, Any]:
        try:
            if target:
                self._desktop.click_current()
            else:
                self._desktop.click_current()
            return {"success": True, "action": "Clicked"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def handle_type_text(self, text: str) -> dict[str, Any]:
        try:
            self._keyboard.type_text(text)
            return {"success": True, "action": f"Typed text ({len(text)} chars)"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def handle_scroll(self, direction: str = "down") -> dict[str, Any]:
        try:
            amount = 1 if direction == "down" else -1
            self._desktop.scroll(amount)
            return {"success": True, "action": f"Scrolled {direction}"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def handle_search(self, query: str) -> dict[str, Any]:
        try:
            await self._browser.initialize()
            await self._browser.search(query)
            return {"success": True, "action": f"Searched for '{query}'"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def handle_browse(self, url: str) -> dict[str, Any]:
        try:
            await self._browser.initialize()
            await self._browser.navigate(url)
            return {"success": True, "action": f"Navigated to {url}"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def handle_screenshot(self) -> dict[str, Any]:
        try:
            import time

            filename = f"screenshot_{int(time.time())}.png"
            path = self._desktop.screenshot(filename)
            return {"success": True, "action": "Screenshot saved", "path": path}
        except Exception as e:
            return {"success": False, "error": str(e)}

    async def handle_volume_up(self) -> dict[str, Any]:
        try:
            if self._system == "Windows":
                self._keyboard.hotkey("volumeup")
            return {"success": True, "action": "Volume up"}
        except Exception:
            return {"success": False, "error": "Failed"}

    async def handle_volume_down(self) -> dict[str, Any]:
        try:
            if self._system == "Windows":
                self._keyboard.hotkey("volumedown")
            return {"success": True, "action": "Volume down"}
        except Exception:
            return {"success": False, "error": "Failed"}

    async def handle_mute(self) -> dict[str, Any]:
        try:
            if self._system == "Windows":
                self._keyboard.hotkey("volumemute")
            return {"success": True, "action": "Muted"}
        except Exception:
            return {"success": False, "error": "Failed"}

    async def handle_shutdown(self) -> dict[str, Any]:
        try:
            if self._system == "Windows":
                subprocess.run(["shutdown", "/s", "/t", "10"], capture_output=True, timeout=5)
            return {"success": True, "action": "Shutting down in 10s"}
        except Exception:
            return {"success": False, "error": "Failed"}

    async def handle_lock(self) -> dict[str, Any]:
        try:
            if self._system == "Windows":
                subprocess.run(
                    ["rundll32.exe", "user32.dll,LockWorkStation"], capture_output=True, timeout=5
                )
            return {"success": True, "action": "Locked"}
        except Exception:
            return {"success": False, "error": "Failed"}

    async def handle_sleep(self) -> dict[str, Any]:
        try:
            if self._system == "Windows":
                subprocess.run(
                    ["rundll32.exe", "powrprof.dll,SetSuspendState", "0,1,0"],
                    capture_output=True,
                    timeout=5,
                )
            return {"success": True, "action": "Sleeping"}
        except Exception:
            return {"success": False, "error": "Failed"}

    async def get_current_time(self) -> dict[str, Any]:
        import datetime

        now = datetime.datetime.now()
        return {
            "success": True,
            "action": f"It's {now.strftime('%I:%M %p').lstrip('0')}",
            "time": now.isoformat(),
        }

    async def get_current_date(self) -> dict[str, Any]:
        import datetime

        now = datetime.datetime.now()
        return {
            "success": True,
            "action": f"Today is {now.strftime('%A, %B %d, %Y')}",
            "date": now.isoformat(),
        }
