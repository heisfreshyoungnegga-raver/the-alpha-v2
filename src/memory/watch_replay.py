import asyncio
import time
from typing import Any


class WatchReplay:
    def __init__(self, desktop_controller: Any, keyboard_controller: Any) -> None:
        self._desktop = desktop_controller
        self._keyboard = keyboard_controller
        self._speed = 1.0

    async def replay(
        self,
        events: list[dict[str, Any]],
        speed: float = 1.0,
        slot_values: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        self._speed = speed
        executed = 0
        start = time.perf_counter()

        for event in events:
            try:
                await self._execute_event(event, slot_values)
                executed += 1
                await asyncio.sleep(0.1 / self._speed)
            except Exception as e:
                return {
                    "success": False,
                    "executed": executed,
                    "total": len(events),
                    "error": str(e),
                    "duration_ms": int((time.perf_counter() - start) * 1000),
                }

        return {
            "success": True,
            "executed": executed,
            "total": len(events),
            "duration_ms": int((time.perf_counter() - start) * 1000),
        }

    async def _execute_event(
        self, event: dict[str, Any], slot_values: dict[str, Any] | None
    ) -> None:
        event_type = event.get("type", event.get("action", ""))
        data = event.get("data", event)

        if slot_values:
            data = self._substitute_slots(data, slot_values)

        if event_type in ("click", "left_click"):
            x, y = data.get("x", 0), data.get("y", 0)
            self._desktop.click(x, y)
        elif event_type == "right_click":
            x, y = data.get("x", 0), data.get("y", 0)
            self._desktop.click(x, y, button="right")
        elif event_type == "double_click":
            x, y = data.get("x", 0), data.get("y", 0)
            self._desktop.double_click(x, y)
        elif event_type in ("type", "keyboard"):
            self._keyboard.type_text(data.get("text", ""))
        elif event_type == "key":
            self._keyboard.press(data.get("key", ""))
        elif event_type == "hotkey":
            self._keyboard.hotkey(*data.get("keys", []))
        elif event_type == "scroll":
            self._desktop.scroll(data.get("amount", 1))
        elif event_type == "move":
            x, y = data.get("x", 0), data.get("y", 0)
            self._desktop.move_to(x, y)
        elif event_type == "drag":
            self._desktop.drag(
                data.get("x1", 0),
                data.get("y1", 0),
                data.get("x2", 0),
                data.get("y2", 0),
            )

    def _substitute_slots(
        self, data: dict[str, Any], slot_values: dict[str, Any]
    ) -> dict[str, Any]:
        result = dict[str, Any](data)
        for key, value in result.items():
            if isinstance(value, str) and "{{" in value and "}}" in value:
                for slot_key, slot_value in slot_values.items():
                    value = value.replace(f"{{{{{slot_key}}}}}", str(slot_value))
                result[key] = value
        return result

    def set_speed(self, speed: float) -> None:
        self._speed = max(0.1, min(10.0, speed))
