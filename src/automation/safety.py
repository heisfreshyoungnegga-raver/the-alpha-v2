import re

DANGEROUS_COMMANDS = [
    "rm -rf",
    "format",
    "fdisk",
    "dd if=",
    "mkfs",
    "shutdown -r",
    ":(){ :|:& };:",
    "chmod 777 /",
    "chown -R",
    "mv /",
    "wget",
    "curl.*| sh",
    "bash -c",
    "eval ",
    "__import__",
    "subprocess",
    "os.system",
    "os.popen",
    "shutil.rmtree",
    "pathlib.*unlink",
    "sys.exit",
    "exit()",
    "quit()",
]

FINANCE_COMMANDS = [
    "transfer",
    "send money",
    "payment",
    "wire",
    "ach",
    "bank transfer",
    "bill pay",
    "withdraw",
    "deposit",
    "trade",
    "buy stock",
    "sell stock",
    "order",
]

CONTENT_PATTERNS = [
    re.compile(r"\brm\s+-rf\b", re.IGNORECASE),
    re.compile(r"\bwget\s+http", re.IGNORECASE),
    re.compile(r"\bcurl\s+.*\|", re.IGNORECASE),
    re.compile(r"\b(?:sudo|doas)\s+rm\b", re.IGNORECASE),
    re.compile(r"\b(?:>|>>)\s*/(?:etc|dev|proc|sys)", re.IGNORECASE),
    re.compile(r"\bchmod\s+777\b", re.IGNORECASE),
]


class SafetyChecker:
    async def validate_command(self, command: str, action: str) -> tuple[bool, str]:
        if await self._is_dangerous(command, action):
            return False, "Command blocked by safety checker"

        finance_detected = await self._detect_finance(command, action)
        if finance_detected:
            return False, "Finance action requires REVIEW"

        return True, "Command passed safety check"

    async def _is_dangerous(self, command: str, action: str) -> bool:
        for keyword in DANGEROUS_COMMANDS:
            if keyword.lower() in command.lower():
                return True
        for compiled in CONTENT_PATTERNS:
            if compiled.search(command) or compiled.search(action):
                return True
        return False

    async def _detect_finance(self, command: str, action: str) -> bool:
        combined = f"{command} {action}".lower()
        return any(keyword in combined for keyword in FINANCE_COMMANDS)

    async def sanitize_filename(self, filename: str) -> str:
        sanitized = re.sub(r"[^\w\-_. ]", "", filename)
        sanitized = sanitized.strip()
        if not sanitized:
            sanitized = "unnamed"
        return sanitized[:200]

    async def sanitize_path(self, path: str) -> str:
        sanitized = re.sub(r'[<>"|?*]', "", path)
        sanitized = sanitized.strip()
        if ".." in sanitized:
            sanitized = sanitized.replace("..", "")
        return sanitized
