import pytest

from src.automation.safety import SafetyChecker


class TestSafety:
    @pytest.mark.asyncio
    async def test_block_dangerous_commands(self):
        safety = SafetyChecker()
        safe, _reason = await safety.validate_command("rm -rf /", "remove")
        assert safe is False

    @pytest.mark.asyncio
    async def test_allow_safe_commands(self):
        safety = SafetyChecker()
        safe, _reason = await safety.validate_command("open notepad", "open_app")
        assert safe is True

    @pytest.mark.asyncio
    async def test_detect_finance(self):
        safety = SafetyChecker()
        safe, _reason = await safety.validate_command("send money to bob", "transfer")
        assert safe is False

    @pytest.mark.asyncio
    async def test_sanitize_filename(self):
        safety = SafetyChecker()
        result = await safety.sanitize_filename("hello<>world.txt")
        assert ">" not in result
        assert "<" not in result

    @pytest.mark.asyncio
    async def test_sanitize_path_no_traversal(self):
        safety = SafetyChecker()
        result = await safety.sanitize_path("../../etc/passwd")
        assert ".." not in result


class TestIntentParser:
    @pytest.mark.asyncio
    async def test_parse_open_app(self):
        from src.ai.intent import IntentParser

        parser = IntentParser()
        result = await parser.parse("open notepad")
        assert result["intent"] == "open_app"
        assert result["params"]["target"] == "notepad"

    @pytest.mark.asyncio
    async def test_parse_time(self):
        from src.ai.intent import IntentParser

        parser = IntentParser()
        result = await parser.parse("what's the time")
        assert result["intent"] == "what_time"
