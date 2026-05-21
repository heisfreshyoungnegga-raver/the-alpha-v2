import shutil
from pathlib import Path


def ensure_dir(path: str | Path) -> Path:
    p = Path(path).expanduser().resolve()
    p.mkdir(parents=True, exist_ok=True)
    return p


def safe_delete(path: str | Path) -> bool:
    p = Path(path).expanduser().resolve()
    if not p.exists():
        return True
    try:
        if p.is_file():
            p.unlink()
        else:
            shutil.rmtree(p)
        return True
    except (OSError, PermissionError):
        return False


def get_file_size(path: str | Path) -> int:
    p = Path(path).expanduser().resolve()
    if p.is_file():
        return p.stat().st_size
    return 0


def get_directory_size(path: str | Path) -> int:
    total = 0
    p = Path(path).expanduser().resolve()
    if not p.exists():
        return 0
    for entry in p.rglob("*"):
        if entry.is_file():
            total += entry.stat().st_size
    return total


def format_size(bytes_: float) -> str:
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if bytes_ < 1024:
            return f"{bytes_:.1f} {unit}"
        bytes_ /= 1024
    return f"{bytes_:.1f} PB"


def list_files(directory: str | Path, pattern: str = "*") -> list[Path]:
    p = Path(directory).expanduser().resolve()
    if not p.exists():
        return []
    return sorted(p.glob(pattern))


def copy_with_metadata(src: str | Path, dst: str | Path) -> Path:
    src_p = Path(src).expanduser().resolve()
    dst_p = Path(dst).expanduser().resolve()
    shutil.copy2(src_p, dst_p)
    return dst_p
