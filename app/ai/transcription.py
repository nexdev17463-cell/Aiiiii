import httpx


class OpenAICompatibleTranscriber:
    """Transcribe short audio files through an OpenAI-compatible API."""

    def __init__(self, *, api_key: str, base_url: str, model: str) -> None:
        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._model = model

    async def transcribe(self, *, audio: bytes, filename: str = "voice.ogg") -> str:
        if not audio:
            raise ValueError("The Telegram voice message is empty.")

        async with httpx.AsyncClient(
            timeout=httpx.Timeout(60.0, connect=10.0),
            follow_redirects=False,
        ) as client:
            response = await client.post(
                f"{self._base_url}/audio/transcriptions",
                headers={"Authorization": f"Bearer {self._api_key}"},
                data={"model": self._model, "response_format": "json"},
                files={"file": (filename, audio, "audio/ogg")},
            )
            response.raise_for_status()
            payload = response.json()

        text = payload.get("text")
        if not isinstance(text, str) or not text.strip():
            raise ValueError("The transcription provider returned no transcript.")
        return text.strip()[:5000]
