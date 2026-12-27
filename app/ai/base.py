from typing import Protocol


class ResponseProvider(Protocol):
    async def generate(self, *, prompt: str, context: str = "") -> str:
        """Generate a response without exposing provider-specific details to handlers."""
