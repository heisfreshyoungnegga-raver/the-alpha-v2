from typing import Any

APP_KNOWLEDGE: dict[str, dict[str, Any]] = {
    "notepad": {
        "name": "Notepad",
        "controls": {
            "file_menu": "File",
            "edit_menu": "Edit",
            "format_menu": "Format",
            "view_menu": "View",
            "help_menu": "Help",
        },
        "shortcuts": {
            "save": "ctrl+s",
            "open": "ctrl+o",
            "new": "ctrl+n",
            "print": "ctrl+p",
            "undo": "ctrl+z",
            "find": "ctrl+f",
        },
    },
    "calculator": {
        "name": "Calculator",
        "controls": {
            "standard": "Standard",
            "scientific": "Scientific",
            "programmer": "Programmer",
        },
    },
    "chrome": {
        "name": "Google Chrome",
        "controls": {
            "address_bar": "Address bar",
            "bookmarks_bar": "Bookmarks bar",
            "new_tab": "New Tab",
        },
        "shortcuts": {
            "new_tab": "ctrl+t",
            "close_tab": "ctrl+w",
            "open_history": "ctrl+h",
            "bookmark": "ctrl+d",
        },
    },
    "vscode": {
        "name": "Visual Studio Code",
        "controls": {
            "explorer": "Explorer",
            "search": "Search",
            "source_control": "Source Control",
            "extensions": "Extensions",
        },
        "shortcuts": {
            "command_palette": "ctrl+shift+p",
            "open_file": "ctrl+p",
            "toggle_terminal": "ctrl+`",
            "new_file": "ctrl+n",
        },
    },
    "explorer": {
        "name": "File Explorer",
        "controls": {
            "address_bar": "Address bar",
            "search_bar": "Search bar",
            "navigation_pane": "Navigation pane",
        },
        "shortcuts": {
            "new_folder": "ctrl+shift+n",
            "refresh": "f5",
        },
    },
}


class AppKnowledgeBase:
    def get_app_info(self, app_name: str) -> dict[str, Any] | None:
        for key, info in APP_KNOWLEDGE.items():
            if app_name.lower() in key.lower() or app_name.lower() in info["name"].lower():
                return info
        return None

    def get_control(self, app_name: str, control_name: str) -> str | None:
        info = self.get_app_info(app_name)
        if info and "controls" in info:
            for key, value in info["controls"].items():
                if control_name.lower() in key.lower() or control_name.lower() in value.lower():
                    return value  # type: ignore[no-any-return]
        return None

    def get_shortcut(self, app_name: str, action: str) -> str | None:
        info = self.get_app_info(app_name)
        if info and "shortcuts" in info:
            for key, value in info["shortcuts"].items():
                if action.lower() in key.lower():
                    return value  # type: ignore[no-any-return]
        return None

    def get_all_apps(self) -> list[str]:
        return [info["name"] for info in APP_KNOWLEDGE.values()]

    def add_app_info(self, app_name: str, info: dict[str, Any]) -> None:
        APP_KNOWLEDGE[app_name.lower()] = info
