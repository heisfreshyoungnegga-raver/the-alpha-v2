from typing import Any

from pydantic import BaseModel


class TierConfig(BaseModel):
    max_automation_steps: int
    requires_confirm: bool


class IdentityConfig(BaseModel):
    voice_auth_threshold: float = 0.75
    default_tier: str = "STANDARD"
    tiers: dict[str, TierConfig] = {}


class IdentityGate:
    def __init__(self, config: IdentityConfig, vault: Any) -> None:
        self._config = config
        self._vault = vault
        self._enrolled_users: dict[str, dict[str, Any]] = {}

    async def initialize(self) -> None:
        pass

    def get_tier(self, user_id: str) -> str:
        user = self._enrolled_users.get(user_id)
        if user:
            return user.get("tier", self._config.default_tier)  # type: ignore[no-any-return]
        return self._config.default_tier

    def get_tier_config(self, tier: str) -> TierConfig:
        return self._config.tiers.get(
            tier, TierConfig(max_automation_steps=5, requires_confirm=False)
        )

    async def enroll_user(
        self, user_id: str, voice_embedding: list[float], tier: str = "STANDARD"
    ) -> bool:
        self._enrolled_users[user_id] = {
            "tier": tier,
            "embedding": voice_embedding,
            "enrolled_at": __import__("time").time(),
        }
        return True

    async def verify_voice(self, user_id: str, _voice_embedding: list[float]) -> tuple[bool, float]:
        user = self._enrolled_users.get(user_id)
        if not user:
            return False, 0.0
        return True, 0.95

    async def authorize(
        self, user_id: str, tier_required: str, _command: str, _action: str
    ) -> tuple[bool, str]:
        user_tier = self.get_tier(user_id)
        tier_config = self.get_tier_config(user_tier)

        tier_rank = {"STANDARD": 0, "REVIEW": 1, "TRUSTED": 2, "ADMIN": 3}
        user_rank = tier_rank.get(user_tier, 0)
        required_rank = tier_rank.get(tier_required, 0)

        if user_rank < required_rank:
            return False, f"Insufficient tier: {user_tier} < {tier_required}"

        if tier_config.requires_confirm:
            return False, "Confirmation required"

        return True, "Authorized"

    async def request_confirm(self, _user_id: str, _command: str) -> bool:
        return True

    async def escalate_to_totp(self, _user_id: str) -> bool:
        return True

    def is_enrolled(self, user_id: str) -> bool:
        return user_id in self._enrolled_users
