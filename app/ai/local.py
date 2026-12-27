class LocalPlaceholderProvider:
    async def generate(self, *, prompt: str, context: str = "") -> str:
        del prompt, context
        return (
            "Abhi mera AI response provider configure nahi hua hai. "
            "Owner provider setup karne ke baad main jawab de paunga."
        )
