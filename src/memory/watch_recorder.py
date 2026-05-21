import json
import time
from typing import Any


class WatchRecorder:
    def __init__(self, storage_dir: str, max_recordings: int = 50) -> None:
        self._storage_dir = storage_dir
        self._max_recordings = max_recordings
        self._events: list[dict[str, Any]] = []
        self._recording = False
        self._start_time: float | None = None

    def start_recording(self) -> None:
        self._events = []
        self._recording = True
        self._start_time = time.time()

    def record_event(self, event_type: str, data: dict[str, Any]) -> None:
        if not self._recording:
            return
        self._events.append(
            {
                "type": event_type,
                "data": data,
                "timestamp": time.time(),
                "offset_ms": int((time.time() - (self._start_time or time.time())) * 1000),
            }
        )

    def stop_recording(self) -> dict[str, Any] | None:
        if not self._recording:
            return None
        self._recording = False
        if len(self._events) < 2:
            return None
        recording = {
            "id": str(int(time.time())),
            "events": self._events,
            "duration_ms": self._events[-1]["offset_ms"] if self._events else 0,
            "event_count": len(self._events),
            "recorded_at": time.time(),
        }
        self._save_recording(recording)
        return recording

    def _save_recording(self, recording: dict[str, Any]) -> None:
        import os

        os.makedirs(self._storage_dir, exist_ok=True)
        path = os.path.join(self._storage_dir, f"recording_{recording['id']}.json")
        with open(path, "w") as f:
            json.dump(recording, f, indent=2)
        self._cleanup_old()

    def _cleanup_old(self) -> None:
        import glob
        import os

        recordings = sorted(
            glob.glob(os.path.join(self._storage_dir, "recording_*.json")),
            key=os.path.getctime,
        )
        while len(recordings) > self._max_recordings:
            os.remove(recordings.pop(0))

    def load_recording(self, recording_id: str) -> dict[str, Any] | None:
        import json
        import os

        path = os.path.join(self._storage_dir, f"recording_{recording_id}.json")
        if not os.path.exists(path):
            return None
        with open(path) as f:
            return json.load(f)  # type: ignore[no-any-return]

    def list_recordings(self) -> list[dict[str, Any]]:
        import glob
        import json
        import os

        recordings = []
        for path in sorted(
            glob.glob(os.path.join(self._storage_dir, "recording_*.json")),
            key=os.path.getctime,
            reverse=True,
        ):
            with open(path) as f:
                data = json.load(f)
                recordings.append(
                    {
                        "id": data["id"],
                        "duration_ms": data["duration_ms"],
                        "event_count": data["event_count"],
                        "recorded_at": data["recorded_at"],
                    }
                )
        return recordings

    @property
    def is_recording(self) -> bool:
        return self._recording
