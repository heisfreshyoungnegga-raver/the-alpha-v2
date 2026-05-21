import tempfile
from pathlib import Path

import pytest

from src.adaptation.failure_adapter import FailureAdapter
from src.adaptation.gate import AdaptationGate
from src.adaptation.mental_model import MentalModelTracker
from src.core.database import Database


class TestAdaptationGate:
    def test_disabled_by_default(self):
        gate = AdaptationGate()
        assert gate.is_enabled is False

    def test_enable_disable(self):
        gate = AdaptationGate()
        gate.enable()
        assert gate.is_enabled is True
        gate.disable()
        assert gate.is_enabled is False

    def test_toggle(self):
        gate = AdaptationGate()
        assert gate.toggle() is True
        assert gate.toggle() is False

    def test_require_enabled_raises(self):
        gate = AdaptationGate()
        with pytest.raises(RuntimeError):
            gate.require_enabled()


class TestFailureAdapter:
    @pytest.mark.asyncio
    async def test_record_failure(self):
        tmp = tempfile.mkdtemp()
        db = Database(Path(tmp) / "test.db")
        await db.connect()
        await db.migrate()

        adapter = FailureAdapter(db)
        result = await adapter.record_failure("open_app", "open test", "application not found")
        assert result["known"] is False
        assert result["hash"] is not None

        await db.disconnect()

    @pytest.mark.asyncio
    async def test_duplicate_failure_increases_frequency(self):
        tmp = tempfile.mkdtemp()
        db = Database(Path(tmp) / "test.db")
        await db.connect()
        await db.migrate()

        adapter = FailureAdapter(db)
        await adapter.record_failure("open_app", "open test", "error")
        await adapter.record_failure("open_app", "open test", "error")
        patterns = await adapter.get_frequent_failures(min_frequency=1)
        assert len(patterns) >= 1

        await db.disconnect()


class TestMentalModelTracker:
    @pytest.mark.asyncio
    async def test_model_state_transitions(self):
        tracker = MentalModelTracker.__new__(MentalModelTracker)
        tracker._db = None
        tracker._gate = AdaptationGate()
        tracker._graduation_steps = 5

        novice = tracker._compute_next_state("novice", 0.0)
        assert novice == "novice"

        upgraded = tracker._compute_next_state("novice", 0.9)
        assert upgraded == "apprentice"

        degraded = tracker._compute_next_state("apprentice", 0.1)
        assert degraded == "novice"

        expert = tracker._compute_next_state("expert", 0.9)
        assert expert == "master"

        master = tracker._compute_next_state("master", 0.9)
        assert master == "master"

    def test_mental_states_order(self):
        from src.adaptation.mental_model import MENTAL_STATES

        assert MENTAL_STATES == ["novice", "apprentice", "practitioner", "expert", "master"]
