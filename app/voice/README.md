# Voice messages and audio replies

Voice features operate in private chats only. The bot does not join live group voice chats or process group voice messages.

## Voice transcription

1. Configure an OpenAI-compatible transcription endpoint in `LLM_BASE_URL`.
2. Set `STT_API_KEY` (or reuse `LLM_API_KEY` if the same provider key supports transcription).
3. Set `STT_MODEL` to a transcription model supported by that endpoint.
4. Set `VOICE_ENABLED=true` and restart the bot.
5. In the bot's private chat, send `/voice on`.

The default model name is `whisper-large-v3-turbo`, suitable for providers that expose a compatible transcription API. Verify the exact model identifier and supported audio formats with your provider.

## Text-to-speech audio replies

1. Confirm that your AI provider supports the OpenAI-compatible `POST /audio/speech` endpoint.
2. Set `TTS_ENABLED=true`.
3. Set `TTS_BASE_URL` to the provider API base URL (without `/audio/speech`). If blank, the app uses `LLM_BASE_URL`.
4. Set `TTS_API_KEY` (or reuse `LLM_API_KEY` when the provider uses the same key).
5. Set `TTS_MODEL` and `TTS_VOICE` to identifiers supported by that speech provider. The defaults are `tts-1` and `alloy`, but those values are not universal.
6. Keep `TTS_FORMAT=mp3`; the Telegram integration sends the generated MP3 as an audio attachment.
7. Restart the bot, then each person sends `/tts on` in the private chat.

Use `/tts off` to revoke consent. Text replies continue even if speech generation fails. Only the first 1,200 characters of an answer are sent for speech generation. Generated audio is held in memory and sent to Telegram; this app does not write it to local disk.

The assistant response text is transmitted to the configured speech provider. Review that provider's data retention, privacy, and billing terms. TTS is a separate paid/limited capability for many providers; a provider supporting chat or transcription does not necessarily support speech generation.

## Privacy and limits

- Voice transcription and TTS are disabled by default.
- Each person must opt in separately with `/voice on` and/or `/tts on`.
- `/voice off` and `/tts off` revoke the respective consent.
- Incoming voice audio is downloaded into memory and is not written to local disk by this application.
- Incoming audio is sent to the configured transcription provider.
- Transcripts are not saved to conversation memory unless the person separately enabled `/remember on` and the owner enabled `MEMORY_ENABLED=true`.
- The bot accepts incoming voice messages up to 90 seconds and 10 MB.
- Group voice messages are ignored. Live voice-chat participation is not supported by the standard Bot API.
