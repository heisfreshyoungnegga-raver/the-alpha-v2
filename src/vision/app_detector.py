import platform
from typing import Any

import psutil


class AppDetector:
    def __init__(self) -> None:
        self._system = platform.system()
        self._known_apps: dict[str, Any] = {}

    async def get_foreground_app(self) -> dict[str, Any]:
        try:
            if self._system == "Windows":
                import pygetwindow as gw  # type: ignore[import-untyped]

                window = gw.getActiveWindow()
                if window:
                    return {
                        "name": window.title,
                        "process": self._get_process_for_window(window.title),
                        "bounds": [window.left, window.top, window.right, window.bottom],
                    }
            elif self._system == "Darwin":
                import subprocess

                result = subprocess.run(
                    [
                        "osascript",
                        "-e",
                        'tell application "System Events" to get name of first application process whose frontmost is true',  # noqa: E501
                    ],
                    capture_output=True,
                    text=True,
                    timeout=5,
                )
                if result.stdout.strip():
                    return {"name": result.stdout.strip(), "process": result.stdout.strip()}
            return {"name": "Unknown", "process": "unknown"}
        except Exception:
            return {"name": "Unknown", "process": "unknown"}

    def _get_process_for_window(self, window_title: str) -> str:
        for proc in psutil.process_iter(["name", "pid"]):
            try:
                if proc.info["name"] and window_title.lower() in proc.info["name"].lower():
                    return proc.info["name"]  # type: ignore[no-any-return]
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        return "unknown"

    async def list_running_apps(self) -> list[dict[str, Any]]:
        apps = []
        for proc in psutil.process_iter(["name", "pid", "cpu_percent", "memory_percent"]):
            try:
                pinfo = proc.info
                if pinfo["name"] and pinfo["name"] != "System Idle Process":
                    apps.append(
                        {
                            "name": pinfo["name"],
                            "pid": pinfo["pid"],
                            "cpu": pinfo["cpu_percent"] or 0,
                            "memory": pinfo["memory_percent"] or 0,
                        }
                    )
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        return sorted(apps, key=lambda a: -a["cpu"])[:20]

    async def is_app_running(self, app_name: str) -> bool:
        for proc in psutil.process_iter(["name"]):
            try:
                if proc.info["name"] and app_name.lower() in proc.info["name"].lower():
                    return True
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue
        return False
