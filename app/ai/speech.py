import httpx


class OpenAICompatibleSpeechGenerator:
    """Generate MP3 speech from text using an OpenAI-compatible speech endpoint."""

    def __init__(
        self, *, api_key: str, base_url: str, model: str, voice: str, audio_format: str
    ) -> None:
        self._api_key = api_key
        self._base_url = base_url.rstrip("/")
        self._model = model
        self._voice = voice
        self._audio_format = audio_format

    async def generate(self, *, text: str) -> bytes:
        clean_text = text.strip()
        if not clean_text:
            raise ValueError("Text for speech generation cannot be empty.")
        if len(clean_text) > 1200:
            clean_text = clean_text[:1200]

        async with httpx.AsyncClient(
            timeout=httpx.Timeout(60.0, connect=10.0),
            follow_redirects=False,
        ) as client:
            response = await client.post(
                f"{self._base_url}/audio/speech",
                headers={
                    "Authorization": f"Bearer {self._api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": self._model,
                    "input": clean_text,
                    "voice": self._voice,
                    "response_format": self._audio_format,
                },
            )
            response.raise_for_status()
            audio = response.content

        if not audio:
            raise ValueError("The speech provider returned an empty audio file.")
        return audio
