from app.ai.base import ResponseProvider


class LocalPlaceholderProvider:
    async def generate(self, *, prompt: str, context: str = "") -> str:
        del context
        return (
            "Abhi mera AI response provider configure nahi hua hai. "
            "Owner provider setup karne ke baad main jawab de paunga."
        )
