from typing import Any

import numpy as np


class DualVeracityGrounding:
    def __init__(self) -> None:
        self._confidence_threshold = 0.7

    async def fuse(
        self, vision_elements: list[dict[str, Any]], uia_tree: dict[str, Any] | None
    ) -> list[dict[str, Any]]:
        fused = list(vision_elements)
        if not uia_tree:
            return fused
        uia_elements = self._flatten_tree(uia_tree)
        for uia_el in uia_elements:
            if not self._overlaps_with_existing(uia_el, fused):
                fused.append(uia_el)
        return fused

    def _flatten_tree(self, tree: dict[str, Any], depth: int = 0) -> list[dict[str, Any]]:
        if depth > 10:
            return []
        elements = []
        if tree.get("rectangle") or tree.get("name"):
            elements.append(tree)
        for child in tree.get("children", []):
            elements.extend(self._flatten_tree(child, depth + 1))
        return elements

    def _overlaps_with_existing(
        self, element: dict[str, Any], existing: list[dict[str, Any]]
    ) -> bool:
        rect = element.get("rectangle")
        if not rect:
            return False
        for ex in existing:
            ex_rect = ex.get("bbox") or ex.get("rectangle")
            if not ex_rect:
                continue
            if self._iou(rect, ex_rect) > 0.5:
                return True
        return False

    def _iou(self, rect1: list[int], rect2: list[int]) -> float:
        x1 = max(rect1[0], rect2[0])
        y1 = max(rect1[1], rect2[1])
        x2 = min(rect1[2], rect2[2])
        y2 = min(rect1[3], rect2[3])
        intersection = max(0, x2 - x1) * max(0, y2 - y1)
        area1 = (rect1[2] - rect1[0]) * (rect1[3] - rect1[1])
        area2 = (rect2[2] - rect2[0]) * (rect2[3] - rect2[1])
        union = area1 + area2 - intersection
        if union == 0:
            return 0.0
        return intersection / union

    async def verify_element(
        self, _element: dict[str, Any], _screenshot: np.ndarray
    ) -> tuple[bool, float]:
        return True, 0.9
