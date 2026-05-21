from typing import Any


class UIATreeReader:
    def __init__(self) -> None:
        self._uia = None

    async def initialize(self) -> None:
        try:
            from pywinauto import Desktop  # type: ignore[import-untyped]

            self._uia = Desktop(backend="uia")
        except Exception:
            self._uia = None

    async def get_active_window_tree(self) -> dict[str, Any] | None:
        if not self._uia:
            return None
        try:  # type: ignore[unreachable]
            window = self._uia.window()
            return await self._walk_tree(window)
        except Exception:
            return None

    async def _walk_tree(self, element: Any, depth: int = 0) -> dict[str, Any] | None:
        if depth > 10:
            return None
        try:
            info = {
                "name": element.window_text() if hasattr(element, "window_text") else "",
                "control_type": element.element_info.control_type
                if hasattr(element, "element_info")
                else "",
                "rectangle": None,
            }
            try:
                rect = element.rectangle()
                info["rectangle"] = [rect.left, rect.top, rect.right, rect.bottom]
            except Exception:
                pass
            children = []
            try:
                for child in element.children():
                    child_info = await self._walk_tree(child, depth + 1)
                    if child_info:
                        children.append(child_info)
            except Exception:
                pass
            if children:
                info["children"] = children
            return info
        except Exception:
            return None

    async def find_element_by_name(self, name: str) -> dict[str, Any] | None:
        if not self._uia:
            return None
        try:  # type: ignore[unreachable]
            window = self._uia.window()
            return await self._search_by_name(window, name)
        except Exception:
            return None

    async def _search_by_name(
        self, element: Any, name: str, depth: int = 0
    ) -> dict[str, Any] | None:
        if depth > 10:
            return None
        try:
            el_name = element.window_text() if hasattr(element, "window_text") else ""
            if name.lower() in el_name.lower():
                return {
                    "name": el_name,
                    "control_type": element.element_info.control_type
                    if hasattr(element, "element_info")
                    else "",
                }
            try:
                for child in element.children():
                    result = await self._search_by_name(child, name, depth + 1)
                    if result:
                        return result
            except Exception:
                pass
        except Exception:
            pass
        return None

    @property
    def is_available(self) -> bool:
        return self._uia is not None

    async def close(self) -> None:
        self._uia = None
