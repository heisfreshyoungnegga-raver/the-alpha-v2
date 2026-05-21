from typing import Any

from src.automation.handlers import ActionHandlers
from src.automation.safety import SafetyChecker
from src.security.audit import get_audit_log
from src.security.identity import IdentityGate

INTENT_HANDLER_MAP: dict[str, str] = {
    "open_app": "handle_open_app",
    "close_app": "handle_close_app",
    "click": "handle_click",
    "type_text": "handle_type_text",
    "scroll": "handle_scroll",
    "search": "handle_search",
    "browse": "handle_browse",
    "screenshot": "handle_screenshot",
    "volume_up": "handle_volume_up",
    "volume_down": "handle_volume_down",
    "mute": "handle_mute",
    "shutdown": "handle_shutdown",
    "lock": "handle_lock",
    "sleep": "handle_sleep",
    "what_time": "get_current_time",
    "what_date": "get_current_date",
}


class AutomationExecutor:
    def __init__(self, config: Any, identity: IdentityGate | None, vault: Any) -> None:
        self._config = config
        self._identity = identity
        self._vault = vault
        self._handlers = ActionHandlers(config)
        self._safety = SafetyChecker()
        self._audit = get_audit_log()

    async def initialize(self) -> None:
        pass

    async def execute(
        self, intent: str, params: dict[str, Any], user_id: str = "default"
    ) -> dict[str, Any]:
        safe, reason = await self._safety.validate_command(
            params.get("raw", ""),
            intent,
        )
        if not safe:
            self._audit.record(
                "command_blocked",
                user_id,
                intent,
                "safety",
                "denied",
                {"reason": reason},
                severity="warning",
            )
            return {"success": False, "error": reason}

        if self._identity:
            tier_required = self._get_tier_for_intent(intent)
            authorized, auth_reason = await self._identity.authorize(
                user_id,
                tier_required,
                params.get("raw", ""),
                intent,
            )
            if not authorized:
                if "requires_confirm" in auth_reason:
                    confirmed = await self._identity.request_confirm(user_id, params.get("raw", ""))
                    if not confirmed:
                        return {"success": False, "error": "Command denied by user"}
                else:
                    return {"success": False, "error": auth_reason}

        handler_name = INTENT_HANDLER_MAP.get(intent)
        if not handler_name:
            return {"success": False, "error": f"No handler for intent: {intent}"}

        handler = getattr(self._handlers, handler_name, None)
        if not handler:
            return {"success": False, "error": f"Handler not found: {handler_name}"}

        try:
            target = params.get("target", "")
            result = await handler(target) if target else await handler()
            self._audit.record(
                "command_executed",
                user_id,
                intent,
                intent,
                "success" if result.get("success") else "failed",
                {"params": params, "result": result},
            )
            return result  # type: ignore[no-any-return]
        except Exception as e:
            self._audit.record(
                "command_error",
                user_id,
                intent,
                intent,
                "error",
                {"error": str(e)},
                severity="error",
            )
            return {"success": False, "error": str(e)}

    def _get_tier_for_intent(self, intent: str) -> str:
        sensitive = {"shutdown", "lock", "sleep", "browse", "search"}
        finance = {"transfer", "payment", "withdraw"}
        if intent in finance:
            return "REVIEW"
        if intent in sensitive:
            return "TRUSTED"
        return "STANDARD"

    async def shutdown(self) -> None:
        pass
