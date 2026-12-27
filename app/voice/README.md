# Voice messages

This feature handles short Telegram voice messages in private chats only. It does not join live group voice chats or process group voice messages.

## Enable it

1. Configure an OpenAI-compatible transcription endpoint in `LLM_BASE_URL`.
2. Set `STT_API_KEY` (or reuse `LLM_API_KEY` if the same provider key supports transcription).
3. Set `STT_MODEL` to a transcription model supported by that endpoint.
4. Set `VOICE_ENABLED=true` and restart the bot.
5. In the bot's private chat, send `/voice on`.

The default model name is `whisper-large-v3-turbo`, suitable for providers that expose a compatible transcription API. Verify the exact model identifier and supported audio formats with your provider.

## Privacy and limits

- Voice processing is disabled by default.
- Each person must opt in with `/voice on` in their private chat.
- `/voice off` revokes that consent.
- Voice audio is downloaded into memory for processing and is not written to local disk by this application.
- The audio is sent to the configured transcription provider. Check that provider's retention and privacy terms.
- Transcripts are not saved to conversation memory unless the person separately enabled `/remember on` and the owner enabled `MEMORY_ENABLED=true`.
- The bot accepts voice messages up to 90 seconds and 10 MB.
- Group voice messages are ignored. Live voice-chat participation is not supported by the standard Bot API.
