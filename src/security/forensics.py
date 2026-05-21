import hashlib
import time
from pathlib import Path
from typing import Any


class ForensicCapture:
    def __init__(self, capture_dir: str | Path) -> None:
        self._capture_dir = Path(capture_dir).expanduser().resolve()
        self._capture_dir.mkdir(parents=True, exist_ok=True)

    def _sha256(self, data: bytes) -> str:
        return hashlib.sha256(data).hexdigest()

    def capture_state(self, state_data: dict[str, Any], trigger: str = "manual") -> dict[str, Any]:
        import json

        timestamp = int(time.time())
        filename = f"state_{timestamp}_{trigger}.json"
        filepath = self._capture_dir / filename
        content = json.dumps(state_data, indent=2).encode("utf-8")
        filepath.write_bytes(content)
        return {
            "file_path": str(filepath),
            "sha256": self._sha256(content),
            "size_bytes": len(content),
            "captured_at": timestamp,
        }

    def verify_integrity(self, file_path: str | Path, expected_sha256: str) -> bool:
        p = Path(file_path).expanduser().resolve()
        if not p.exists():
            return False
        actual = self._sha256(p.read_bytes())
        return actual == expected_sha256

    def list_captures(self, _capture_type: str | None = None) -> list[dict[str, Any]]:
        captures = []
        for f in sorted(self._capture_dir.iterdir(), reverse=True):
            if f.is_file():
                captures.append(
                    {
                        "file_path": str(f),
                        "filename": f.name,
                        "size_bytes": f.stat().st_size,
                        "modified_at": f.stat().st_mtime,
                        "sha256": self._sha256(f.read_bytes()),
                    }
                )
        return captures[:100]

    def cleanup_old(self, retention_days: int) -> int:
        cutoff = time.time() - (retention_days * 86400)
        removed = 0
        for f in self._capture_dir.iterdir():
            if f.is_file() and f.stat().st_mtime < cutoff:
                f.unlink()
                removed += 1
        return removed
