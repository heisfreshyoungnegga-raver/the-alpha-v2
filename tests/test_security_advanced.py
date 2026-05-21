import tempfile
from pathlib import Path

import pytest

from src.security.audit import AuditLog
from src.security.forensics import ForensicCapture
from src.security.ltl_checker import LTLRuntimeChecker
from src.security.rate_limiter import RateLimitConfig, RateLimiter


class TestRateLimiter:
    def test_allows_within_limit(self):
        limiter = RateLimiter(RateLimitConfig(max_commands_per_minute=5, max_commands_per_hour=20))
        for _ in range(5):
            assert limiter.check("user1") is True

    def test_blocks_over_limit(self):
        limiter = RateLimiter(RateLimitConfig(max_commands_per_minute=3, max_commands_per_hour=20))
        for _ in range(3):
            limiter.check("user1")
        assert limiter.check("user1") is False

    def test_remaining_counts(self):
        limiter = RateLimiter(RateLimitConfig(max_commands_per_minute=5, max_commands_per_hour=20))
        limiter.check("user1")
        remaining = limiter.remaining("user1")
        assert remaining["remaining_minute"] == 4
        assert remaining["remaining_hour"] == 19

    def test_reset(self):
        limiter = RateLimiter(RateLimitConfig(max_commands_per_minute=1, max_commands_per_hour=10))
        limiter.check("user1")
        limiter.reset("user1")
        remaining = limiter.remaining("user1")
        assert remaining["remaining_minute"] == 1


class TestAuditLog:
    def test_record_and_query(self):
        audit = AuditLog()
        audit.record("login", "user1", "login", "system", "success", severity="info")
        audit.record("command", "user1", "open_app", "automation", "success", severity="info")
        assert len(audit.get_recent()) == 2

    def test_filter_by_event_type(self):
        audit = AuditLog()
        audit.record("login", "user1", "login", "system", "success")
        audit.record("logout", "user1", "logout", "system", "success")
        results = audit.query(event_type="login")
        assert len(results) == 1
        assert results[0]["event_type"] == "login"

    def test_limit_results(self):
        audit = AuditLog()
        for i in range(10):
            audit.record("test", "user1", f"action_{i}", "system", "success")
        assert len(audit.get_recent(limit=3)) == 3


class TestLTLRuntimeChecker:
    def test_check_sql_write_relay_allowed(self):
        checker = LTLRuntimeChecker()
        result = checker.check_sql_write("relay", "INSERT INTO relay_sessions VALUES (1)")
        assert result is True

    def test_check_sql_write_relay_blocked(self):
        checker = LTLRuntimeChecker()
        result = checker.check_sql_write("relay", "INSERT INTO knowledge VALUES (1)")
        assert result is False
        assert checker.violation_count > 0

    def test_check_sql_write_adaptation_allowed(self):
        checker = LTLRuntimeChecker()
        result = checker.check_sql_write("adaptation", "INSERT INTO strategy_memory VALUES (1)")
        assert result is True

    def test_check_all_passes(self):
        checker = LTLRuntimeChecker()
        result = checker.check_all("relay", sql="SELECT * FROM relay_sessions")
        assert result is True


class TestForensicCapture:
    @pytest.mark.asyncio
    async def test_capture_state(self):
        tmp = tempfile.mkdtemp()
        fc = ForensicCapture(tmp)
        result = fc.capture_state({"test": "data"}, trigger="test")
        assert result["sha256"] is not None
        assert result["size_bytes"] > 0
        assert Path(result["file_path"]).exists()

    @pytest.mark.asyncio
    async def test_verify_integrity(self):
        tmp = tempfile.mkdtemp()
        fc = ForensicCapture(tmp)
        result = fc.capture_state({"test": "data"}, trigger="test")
        verified = fc.verify_integrity(result["file_path"], result["sha256"])
        assert verified is True

    @pytest.mark.asyncio
    async def test_verify_tampered(self):
        tmp = tempfile.mkdtemp()
        fc = ForensicCapture(tmp)
        result = fc.capture_state({"test": "data"}, trigger="test")
        tampered = fc.verify_integrity(result["file_path"], "badhash" * 16)
        assert tampered is False
