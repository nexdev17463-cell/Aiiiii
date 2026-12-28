# Aiiiii — Telegram AI Companion

A transparent, owner-managed Telegram AI assistant scaffold. The assistant identifies itself as AI, responds through Telegram's supported Bot API, and keeps group/member memory isolated by Telegram IDs.

## Platform boundary

A standard Telegram Bot API bot cannot join a group voice chat as a normal participant and speak live into it. Live voice-chat participation uses a separately authorized Telegram user session through MTProto; it does not make the Bot API bot itself a voice-chat participant. The intended triggers are a group text request such as \`VC AI\` / \`Hey AI, VC mein aao\`, or a direct invitation to the voice-account identity. After joining, it listens locally for \`Hey AI\` before processing a bounded utterance.

The current voice-chat branch adds disabled-by-default configuration, optional dependencies, and tested trigger phrase matching. Call joining and live audio processing are not yet wired into the application. See [the live voice-chat implementation notes](docs/voice-chat.md).

## Architecture

- \`app/core\`: typed settings, logging, and HTTP health endpoint
- \`app/telegram\`: Bot API lifecycle, commands, private and group message routing
- \`app/ai\`: provider-neutral chat, transcription, and speech adapters
- \`app/memory\`: SQLite-backed, consent-based per-chat/per-user memory and feature consent
- \`app/voice\`: voice-message privacy and platform boundaries
- \`tests\`: unit tests
- \`.github/workflows\`: CI on push and pull request

## Quick start

1. Use Python 3.12.
2. Copy \`.env.example\` to \`.env\`.
3. Configure your Telegram bot token, numeric owner ID, and AI provider.
4. Install with \`pip install -e ".[dev]"\`.
5. Run \`python -m app\`.

See [the complete setup guide](docs/setup.md) for BotFather steps, provider configuration, environment variables, and verification. For persistent hosting and health probes, see the [deployment guide](docs/deployment.md).

Never commit \`.env\`, bot tokens, or AI API keys. Put deployment secrets in the hosting provider's secret manager.

For groups, add the bot and send \`@BotUsername your message\` or reply to one of its messages. It does not answer every group message.

## AI provider

The default \`LLM_PROVIDER=local\` is a placeholder and does not generate real AI answers. For an OpenAI-compatible endpoint, set \`LLM_PROVIDER=openai-compatible\`, \`LLM_BASE_URL\`, \`LLM_MODEL\`, and \`LLM_API_KEY\`. Unknown provider names are rejected instead of silently falling back to the placeholder.

## Voice messages

Voice transcription is disabled by default. The owner must set \`VOICE_ENABLED=true\`, configure \`STT_MODEL\` and \`STT_API_KEY\` (or reuse \`LLM_API_KEY\`), and restart the bot. Each person must then send \`/voice on\` in the private chat. See [voice setup and privacy](app/voice/README.md). Audio is sent to the configured transcription provider but is not stored on the bot's disk.

## Text-to-speech replies

Generated audio replies are disabled by default. The owner enables them with \`TTS_ENABLED=true\` and configures an OpenAI-compatible \`/audio/speech\` endpoint using \`TTS_BASE_URL\`, \`TTS_MODEL\`, \`TTS_VOICE\`, and \`TTS_API_KEY\`. The TTS base URL and key can fall back to \`LLM_BASE_URL\` and \`LLM_API_KEY\` when the same provider supports speech generation. Each person must separately send \`/tts on\` in their private chat. Text replies are still sent; MP3 audio follows. Provider support is not implied by the chat or transcription endpoint—verify that the provider explicitly supports speech generation.

## Memory and privacy

Persistent conversation memory is disabled by default. To enable it, the owner sets \`MEMORY_ENABLED=true\`. Each member must then run \`/remember on\` separately in each chat. Memory is keyed by both chat ID and user ID. \`/remember off\` and \`/forget\` delete that member's saved turns in that chat.

## Commands

- \`/start\`, \`/help\`, \`/about\`: public help
- \`/status\`: owner-only system and database status
- \`/settings\`: owner-only, read-only configuration summary (secrets hidden)
- \`/remember on|off\`: per-chat memory consent
- \`/forget\`: delete per-chat memory and turn it off
- \`/voice on|off\`: private-chat voice transcription consent
- \`/tts on|off\`: private-chat generated audio reply consent

## Health check

The HTTP endpoint \`/healthz\` reports HTTP 503 until Telegram authentication succeeds, then HTTP 200. It is intended for hosting-platform process checks, not proof that the AI provider is working. Configure \`PORT\` when supplied by the host; default is \`8080\`. Set \`HEALTHCHECK_ENABLED=false\` to disable the HTTP listener.

## Development

\`\`\`bash
python -m ruff check .
python -m pytest -q
\`\`\`

GitHub Actions is used for CI and temporary tests, not as a permanent bot host.
