from typing import Any

import numpy as np


class ClickByVision:
    def __init__(self, desktop_controller: Any) -> None:
        self._desktop = desktop_controller
        self._confidence = 0.8

    async def click_element(self, _element_label: str, _screenshot: np.ndarray) -> bool:
        return False

    async def click_coordinates(self, x: int, y: int) -> bool:
        return self._desktop.click(x, y)  # type: ignore[no-any-return]

    async def find_and_click(
        self, _label: str, _screenshot: np.ndarray, elements: list[dict[str, Any]]
    ) -> bool:
        for el in elements:
            bbox = el.get("bbox")
            if not bbox:
                continue
            center_x = (bbox[0] + bbox[2]) // 2
            center_y = (bbox[1] + bbox[3]) // 2
            return await self.click_coordinates(center_x, center_y)
        return False

    async def get_element_center(self, element: dict[str, Any]) -> tuple[int, int] | None:
        bbox = element.get("bbox")
        if bbox and len(bbox) == 4:
            cx = (bbox[0] + bbox[2]) // 2
            cy = (bbox[1] + bbox[3]) // 2
            return (cx, cy)
        rect = element.get("rectangle")
        if rect and len(rect) == 4:
            cx = (rect[0] + rect[2]) // 2
            cy = (rect[1] + rect[3]) // 2
            return (cx, cy)
        return None
