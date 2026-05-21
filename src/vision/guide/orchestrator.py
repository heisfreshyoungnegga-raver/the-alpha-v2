from typing import Any

from src.core.event_bus import EVENT_GUIDE_COMPLETED, EVENT_GUIDE_STEP, get_event_bus
from src.vision.guide.overlay import GuideOverlay
from src.vision.guide.pointer import BezierPointer


class GuideOrchestrator:
    def __init__(self, config: Any) -> None:
        self._overlay = GuideOverlay(color=config.guide_color)
        self._pointer = BezierPointer(
            color=config.guide_color,
            duration_ms=config.bezier_duration_ms,
        )
        self._voice_sync_delay = config.voice_sync_delay_ms / 1000.0
        self._current_step = 0
        self._steps: list[dict[str, Any]] = []
        self._event_bus = get_event_bus()

    async def start_guide(self, app_name: str, task: str) -> bool:
        self._steps = await self._load_guide_steps(app_name, task)
        if not self._steps:
            return False
        self._current_step = 0
        await self._event_bus.publish(
            EVENT_GUIDE_STEP, step=0, total=len(self._steps), instruction="Guide started"
        )
        return True

    async def _load_guide_steps(self, app_name: str, task: str) -> list[dict[str, Any]]:
        guides: dict[tuple[str, str], list[dict[str, Any]]] = {
            ("notepad", "save"): [
                {"instruction": "Click the File menu", "action": "click", "target": [10, 30]},
                {"instruction": "Click Save As", "action": "click", "target": [10, 60]},
                {"instruction": "Type a filename", "action": "type", "text": "document.txt"},
                {"instruction": "Click the Save button", "action": "click", "target": [300, 400]},
            ],
            ("chrome", "search"): [
                {"instruction": "Click the address bar", "action": "click", "target": [200, 50]},
                {"instruction": "Type your search query", "action": "type", "text": "search query"},
                {"instruction": "Press Enter to search", "action": "key", "key": "enter"},
            ],
            ("excel", "summary"): [
                {"instruction": "Open the Review tab", "action": "click", "target": [400, 30]},
                {"instruction": "Click AutoSum", "action": "click", "target": [450, 60]},
                {"instruction": "Select the data range", "action": "click", "target": [200, 150]},
            ],
            ("word", "letter"): [
                {"instruction": "Click the Mailings tab", "action": "click", "target": [350, 30]},
                {"instruction": "Click Start Mail Merge", "action": "click", "target": [400, 60]},
                {
                    "instruction": "Select Step-by-Step Wizard",
                    "action": "click",
                    "target": [450, 90],
                },
            ],
        }
        key = (app_name.lower(), task.lower())
        if key in guides:
            return guides[key]
        return []

    async def execute_step(self, step_index: int) -> dict[str, Any]:
        if step_index >= len(self._steps):
            return {"success": False, "error": "Step out of range"}
        step = self._steps[step_index]
        self._current_step = step_index
        await self._event_bus.publish(
            EVENT_GUIDE_STEP,
            step=step_index,
            total=len(self._steps),
            instruction=step.get("instruction", ""),
        )
        return {"success": True, "step": step, "instruction": step.get("instruction", "")}

    async def next_step(self) -> dict[str, Any] | None:
        if self._current_step >= len(self._steps) - 1:
            return None
        self._current_step += 1
        result = await self.execute_step(self._current_step)
        if self._current_step >= len(self._steps) - 1:
            await self._event_bus.publish(EVENT_GUIDE_COMPLETED, total_steps=len(self._steps))
        return result

    async def previous_step(self) -> dict[str, Any] | None:
        if self._current_step <= 0:
            return None
        self._current_step -= 1
        return await self.execute_step(self._current_step)

    def show_overlay(self, elements: list[dict[str, Any]]) -> None:
        self._overlay.show(elements)

    def highlight_element(self, bbox: list[int]) -> None:
        self._overlay.highlight_element(bbox)

    def animate_pointer(self, start: tuple[int, int], end: tuple[int, int]) -> None:
        self._pointer.animate_to(start[0], start[1], end[0], end[1])

    def hide(self) -> None:
        self._overlay.hide()
        self._pointer.hide()

    def get_progress(self) -> dict[str, Any]:
        return {
            "current_step": self._current_step,
            "total_steps": len(self._steps),
            "progress_pct": round((self._current_step / max(1, len(self._steps))) * 100, 1),
        }
