import re
from typing import Any, TypedDict


class InvariantInfo(TypedDict, total=False):
    description: str
    relay_tables: list[str]
    blocked_tables: list[str]
    allowed_tables: list[str]


INVARIANTS: dict[str, InvariantInfo] = {
    "G(relay_write -> relay_tables_only)": {
        "description": "Relay module must only write to relay_* tables",
        "relay_tables": [
            "relay_sessions",
            "relay_messages",
            "relay_switch_log",
            "relay_session_summaries",
        ],
        "blocked_tables": [
            "knowledge",
            "strategy_memory",
            "mental_models",
            "failure_patterns",
            "adaptation_log",
        ],
    },
    "G(adaptation_write -> adaptation_tables_only)": {
        "description": "Adaptation module must only write to adaptation_* tables",
        "allowed_tables": [
            "strategy_memory",
            "mental_models",
            "failure_patterns",
            "adaptation_log",
        ],
        "blocked_tables": ["relay_sessions", "relay_messages", "knowledge", "forensic_captures"],
    },
    "G(automation_blocked -> no_exec)": {
        "description": "Automation executor must check safety before dispatch",
    },
    "G(auth_required -> gate_checked)": {
        "description": "Identity gate must be checked before any sensitive operation",
    },
    "G(encrypt -> vault.encrypt)": {
        "description": "All message content must be encrypted through vault",
    },
}


class LTLRuntimeChecker:
    def __init__(self) -> None:
        self._violations: list[dict[str, Any]] = []

    def check_sql_write(self, module: str, sql: str) -> bool:
        table_match = re.search(
            r"(?:INSERT\s+INTO|UPDATE|DELETE\s+FROM|REPLACE\s+INTO)\s+(\w+)",
            sql,
            re.IGNORECASE,
        )
        if not table_match:
            return True
        table = table_match.group(1)

        if module == "relay":
            allowed = INVARIANTS["G(relay_write -> relay_tables_only)"]["relay_tables"]
            if table not in allowed:
                self._record_violation(
                    "G(relay_write -> relay_tables_only)", module, f"Writing to {table}"
                )
                return False

        if module == "adaptation":
            allowed = INVARIANTS["G(adaptation_write -> adaptation_tables_only)"]["allowed_tables"]
            if table not in allowed:
                self._record_violation(
                    "G(adaptation_write -> adaptation_tables_only)", module, f"Writing to {table}"
                )
                return False

        return True

    def check_command_authorized(self, module: str, action: str, authorized: bool) -> bool:
        if action in ("shutdown", "lock", "sleep", "transfer", "payment") and not authorized:
            self._record_violation(
                "G(auth_required -> gate_checked)", module, f"Unauthorized {action}"
            )
            return False
        return True

    def _record_violation(self, invariant: str, module: str, detail: str) -> None:
        self._violations.append(
            {
                "invariant": invariant,
                "module": module,
                "detail": detail,
                "description": (INVARIANTS.get(invariant) or {}).get("description", ""),
            }
        )

    def get_violations(self, clear: bool = True) -> list[dict[str, Any]]:
        result = list(self._violations)
        if clear:
            self._violations.clear()
        return result

    @property
    def violation_count(self) -> int:
        return len(self._violations)

    def check_all(
        self,
        module: str,
        sql: str | None = None,
        action: str | None = None,
        authorized: bool | None = None,
    ) -> bool:
        all_pass = True
        if sql and not self.check_sql_write(module, sql):
            all_pass = False
        if (
            action
            and authorized is not None
            and not self.check_command_authorized(module, action, authorized)
        ):
            all_pass = False
        return all_pass
