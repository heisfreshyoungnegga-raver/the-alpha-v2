import time
from dataclasses import dataclass, field
from typing import Any


@dataclass
class AuditEntry:
    timestamp: float
    event_type: str
    user_id: str
    action: str
    resource: str
    result: str
    details: dict[str, Any] = field(default_factory=dict)
    ip_address: str = ""
    severity: str = "info"


class AuditLog:
    def __init__(self) -> None:
        self._entries: list[AuditEntry] = []
        self._max_entries = 10000

    def record(
        self,
        event_type: str,
        user_id: str,
        action: str,
        resource: str,
        result: str,
        details: dict[str, Any] | None = None,
        ip_address: str = "",
        severity: str = "info",
    ) -> None:
        entry = AuditEntry(
            timestamp=time.time(),
            event_type=event_type,
            user_id=user_id,
            action=action,
            resource=resource,
            result=result,
            details=details or {},
            ip_address=ip_address,
            severity=severity,
        )
        self._entries.append(entry)
        if len(self._entries) > self._max_entries:
            self._entries = self._entries[-self._max_entries // 2 :]

    def query(
        self,
        event_type: str | None = None,
        user_id: str | None = None,
        severity: str | None = None,
        limit: int = 100,
    ) -> list[dict[str, Any]]:
        results = []
        for e in reversed(self._entries):
            if event_type and e.event_type != event_type:
                continue
            if user_id and e.user_id != user_id:
                continue
            if severity and e.severity != severity:
                continue
            results.append(
                {
                    "timestamp": e.timestamp,
                    "event_type": e.event_type,
                    "user_id": e.user_id,
                    "action": e.action,
                    "resource": e.resource,
                    "result": e.result,
                    "details": e.details,
                    "severity": e.severity,
                }
            )
            if len(results) >= limit:
                break
        return results

    def get_recent(self, limit: int = 50) -> list[dict[str, Any]]:
        return self.query(limit=limit)

    def clear(self) -> None:
        self._entries.clear()


_audit = AuditLog()


def get_audit_log() -> AuditLog:
    return _audit
