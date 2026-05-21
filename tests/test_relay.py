from src.relay.state_extractor import CircuitBreaker


class TestCircuitBreaker:
    def test_closed_by_default(self):
        cb = CircuitBreaker(threshold=3, reset_seconds=60)
        assert cb.is_open is False
        assert cb.state == "closed"

    def test_opens_on_threshold(self):
        cb = CircuitBreaker(threshold=3, reset_seconds=60)
        cb.record_failure()
        assert cb.is_open is False
        cb.record_failure()
        assert cb.is_open is False
        cb.record_failure()
        assert cb.is_open is True
        assert cb.state == "open"

    def test_resets_after_success(self):
        cb = CircuitBreaker(threshold=2, reset_seconds=60)
        cb.record_failure()
        cb.record_failure()
        assert cb.is_open is True
        cb.record_success()
        assert cb.is_open is False
        assert cb.state == "closed"
