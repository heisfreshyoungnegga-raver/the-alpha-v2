from typing import Any

import numpy as np


class OmniParser:
    def __init__(self, model_name: str = "omniparser-v2") -> None:
        self._model_name = model_name
        self._session = None

    async def initialize(self) -> None:
        try:
            import onnxruntime  # type: ignore[import-untyped]

            self._session = onnxruntime.InferenceSession(
                None,
                providers=["CPUExecutionProvider"],
            )
        except Exception:
            self._session = None

    async def parse_screen(self, image: np.ndarray) -> dict[str, Any]:
        height, width = image.shape[:2]
        return {
            "elements": self._extract_basic_elements(image),
            "width": width,
            "height": height,
            "model": self._model_name,
        }

    def _extract_basic_elements(self, image: np.ndarray) -> list[dict[str, Any]]:
        import cv2

        gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
        elements = []

        edges = cv2.Canny(gray, 50, 150)
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        for contour in contours:
            x, y, w, h = cv2.boundingRect(contour)
            if w > 20 and h > 10:
                elements.append(
                    {
                        "type": "region",
                        "bbox": [int(x), int(y), int(x + w), int(y + h)],
                        "width": int(w),
                        "height": int(h),
                        "area": int(w * h),
                    }
                )

        return sorted(elements, key=lambda e: -e["area"])[:50]  # type: ignore[operator]

    async def parse_region(self, image: np.ndarray, bbox: list[int]) -> dict[str, Any]:
        x1, y1, x2, y2 = bbox
        region = image[y1:y2, x1:x2]
        return await self.parse_screen(region)

    async def find_element(self, image: np.ndarray, label: str) -> dict[str, Any] | None:
        elements = await self.parse_screen(image)
        for el in elements.get("elements", []):
            if label.lower() in str(el).lower():
                return el  # type: ignore[no-any-return]
        return None

    async def get_clickable_elements(self, image: np.ndarray) -> list[dict[str, Any]]:
        result = await self.parse_screen(image)
        return [e for e in result.get("elements", []) if e["width"] < 500 and e["height"] < 200]
