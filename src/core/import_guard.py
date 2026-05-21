from pathlib import Path

ALLOWED_IMPORTS: dict[str, list[str]] = {
    "core": [
        "src.core",
        "src.utils",
        "json",
        "yaml",
        "asyncio",
        "logging",
        "pathlib",
        "datetime",
        "typing",
        "os",
    ],
    "security": [
        "src.core",
        "src.utils",
        "cryptography",
        "argon2",
        "hashlib",
        "hmac",
        "secrets",
        "base64",
    ],
    "voice": [
        "src.core",
        "src.security",
        "src.utils",
        "sounddevice",
        "soundfile",
        "numpy",
        "onnxruntime",
        "asyncio",
    ],
    "ai": ["src.core", "src.security", "src.utils", "litellm", "httpx", "json", "asyncio"],
    "automation": [
        "src.core",
        "src.security",
        "src.utils",
        "pyautogui",
        "playwright",
        "pynput",
        "pywinauto",
        "PIL",
        "cv2",
        "mss",
    ],
    "vision": [
        "src.core",
        "src.automation",
        "src.security",
        "src.utils",
        "mss",
        "PIL",
        "cv2",
        "numpy",
        "onnxruntime",
    ],
    "memory": [
        "src.core",
        "src.relay",
        "src.security",
        "src.utils",
        "json",
        "httpx",
        "asyncio",
        "datetime",
    ],
    "adaptation": ["src.core", "src.memory", "src.utils", "json", "asyncio", "datetime"],
    "relay": [
        "src.core",
        "src.security",
        "src.ai",
        "src.voice",
        "src.automation",
        "src.memory",
        "src.utils",
        "asyncio",
        "json",
        "datetime",
    ],
    "api": [
        "src.core",
        "src.relay",
        "src.security",
        "src.voice",
        "src.automation",
        "src.memory",
        "src.utils",
        "fastapi",
        "websockets",
        "uvicorn",
        "json",
    ],
}

ENFORCED = False


def enforce() -> None:
    global ENFORCED
    ENFORCED = True


def check_import(module_name: str, caller_file: str) -> None:
    if not ENFORCED:
        return
    caller_path = Path(caller_file).resolve()
    src_dir = None
    for parent in caller_path.parents:
        if (parent / "src").exists():
            src_dir = parent / "src"
            break
    if not src_dir:
        return
    try:
        caller_rel = caller_path.relative_to(src_dir)
    except ValueError:
        return
    caller_module = str(caller_rel.parent).replace("\\", ".").replace("/", ".")
    caller_top = caller_module.split(".")[0] if caller_module else ""
    if not caller_top:
        return
    allowed = ALLOWED_IMPORTS.get(caller_top, [])
    if not allowed:
        return
    module_top = module_name.split(".")[0]
    if module_top.startswith("src."):
        import_top = module_top[4:]
    elif module_top == "src":
        import_top = "src"
    else:
        return
    if import_top not in allowed and not module_name.startswith("src." + caller_top):
        print(
            f"IMPORT GUARD: {caller_file} attempted to import {module_name} "
            f"(top-level module: {import_top}) which is not in allowed list: {allowed}"
        )
        if ENFORCED:
            raise ImportError(
                f"Blocked import: {module_name} in {caller_top} module. Allowed: {allowed}"
            )
