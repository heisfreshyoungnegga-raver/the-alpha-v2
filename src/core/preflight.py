import functools
import importlib.util
import sys
from collections.abc import Callable
from pathlib import Path
from typing import Any


class PreflightCheck:
    def __init__(self) -> None:
        self.checks: list[dict[str, Any]] = []
        self.failures: list[str] = []

    def add_check(self, name: str, description: str, check_fn: Callable[[], bool]) -> None:
        self.checks.append({"name": name, "description": description, "fn": check_fn})

    def run_all(self) -> bool:
        self.failures.clear()
        all_passed = True
        for check in self.checks:
            try:
                result = check["fn"]()
                if not result:
                    self.failures.append(f"FAILED: {check['name']} - {check['description']}")
                    all_passed = False
            except Exception as e:
                self.failures.append(f"ERROR: {check['name']} - {check['description']}: {e}")
                all_passed = False
        return all_passed


def check_python_version(min_version: tuple[Any, ...] = (3, 11)) -> bool:
    return sys.version_info >= min_version


def check_module_available(module_name: str) -> bool:
    return importlib.util.find_spec(module_name) is not None


def check_file_exists(path: str | Path) -> bool:
    return Path(path).expanduser().resolve().exists()


def check_directory_writable(path: str | Path) -> bool:
    p = Path(path).expanduser().resolve()
    try:
        p.mkdir(parents=True, exist_ok=True)
        test_file = p / ".write_test"
        test_file.write_text("")
        test_file.unlink()
        return True
    except (OSError, PermissionError):
        return False


def create_phase_checks(phase: int) -> list[tuple[str, str, Callable[[], bool]]]:
    phase_requirements = {
        0: ["yaml", "aiosqlite", "cryptography", "pydantic", "httpx", "websockets"],
        1: ["argon2", "cryptography"],
        2: ["litellm"],
        3: ["sounddevice", "soundfile", "onnxruntime"],
        4: ["pyautogui", "playwright", "mss", "PIL"],
        5: ["mss", "PIL", "cv2"],
        6: ["httpx", "json"],
        7: ["json", "datetime"],
        8: ["json", "datetime"],
        9: ["json", "datetime"],
        10: ["speechbrain"],
    }
    modules = phase_requirements.get(phase, [])
    checks: list[tuple[str, str, Callable[[], bool]]] = [
        ("python_version", "Python >= 3.11", check_python_version)
    ]
    for mod in modules:
        checks.append(
            (
                f"module_{mod}",
                f"Module '{mod}' available",
                functools.partial(check_module_available, mod),
            )
        )
    return checks


def run_preflight(phase: int = 0) -> bool:
    checker = PreflightCheck()
    for name, desc, fn in create_phase_checks(phase):
        checker.add_check(name, desc, fn)
    result = checker.run_all()
    if not result:
        print("=" * 60)
        print("PREFLIGHT FAILURES:")
        for f in checker.failures:
            print(f"  {f}")
        print("=" * 60)
    return result
