import subprocess


class ClipboardController:
    def get_text(self) -> str:
        try:
            import pyperclip

            return pyperclip.paste()
        except ImportError:
            return self._fallback_get()

    def set_text(self, text: str) -> bool:
        try:
            import pyperclip

            pyperclip.copy(text)
            return True
        except ImportError:
            return self._fallback_set(text)

    def _fallback_get(self) -> str:
        try:
            import platform

            system = platform.system()
            if system == "Windows":
                result = subprocess.run(
                    ["powershell", "-command", "Get-Clipboard"],
                    capture_output=True,
                    text=True,
                    timeout=5,
                )
                return result.stdout.strip()
            elif system == "Darwin":
                result = subprocess.run(
                    ["pbpaste"],
                    capture_output=True,
                    text=True,
                    timeout=5,
                )
                return result.stdout.strip()
            else:
                result = subprocess.run(
                    ["xclip", "-selection", "clipboard", "-o"],
                    capture_output=True,
                    text=True,
                    timeout=5,
                )
                return result.stdout.strip()
        except Exception:
            return ""

    def _fallback_set(self, text: str) -> bool:
        try:
            import platform

            system = platform.system()
            if system == "Windows":
                subprocess.run(
                    ["powershell", "-command", f"Set-Clipboard -Value '{text}'"],
                    capture_output=True,
                    timeout=5,
                )
                return True
            elif system == "Darwin":
                p = subprocess.run(["pbcopy"], input=text.encode(), timeout=5)
                return p.returncode == 0
            else:
                p = subprocess.run(
                    ["xclip", "-selection", "clipboard"],
                    input=text.encode(),
                    timeout=5,
                )
                return p.returncode == 0
        except Exception:
            return False

    def clear(self) -> bool:
        return self.set_text("")
