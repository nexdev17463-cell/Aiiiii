# Setup guide

This project needs a Telegram bot token and an AI provider API key. Voice transcription and speech generation may require separate provider credentials. Never paste credentials into chat, commit them to Git, or put them in a public issue.

## 1. Create the Telegram bot

1. Open Telegram and chat with the official `@BotFather`.
2. Send `/newbot`, follow its prompts, and copy the token.
3. Keep the token private. If it is exposed, revoke it with BotFather and create a replacement.

## 2. Find your Telegram numeric user ID

Use a trusted Telegram user-ID lookup bot or another trusted method to obtain your numeric Telegram user ID. Set that number as `OWNER_TELEGRAM_ID`. Do not use your username; the application checks the numeric ID.

## 3. Configure an AI provider

The default `LLM_PROVIDER=local` is only a placeholder. It does not call an AI model.

For an OpenAI-compatible provider, configure all four values:

- `LLM_PROVIDER=openai-compatible`
- `LLM_BASE_URL`: provider's documented API base URL, without the `/chat/completions` suffix
- `LLM_MODEL`: exact model identifier supported by that provider
- `LLM_API_KEY`: private API key

Provider pricing, model availability, and free usage limits can change. Check the provider's current documentation before choosing a model.

## 4. Configure environment variables

Copy `.env.example` to `.env` for a local run, then fill in:

```dotenv
TELEGRAM_BOT_TOKEN=your_private_telegram_token
OWNER_TELEGRAM_ID=123456789
LLM_PROVIDER=openai-compatible
LLM_BASE_URL=https://api.example.com/v1
LLM_MODEL=your-model-id
LLM_API_KEY=your_private_provider_key
LLM_TIMEOUT_SECONDS=35
MEMORY_ENABLED=false
MEMORY_MAX_TURNS=100
HEALTHCHECK_ENABLED=true
PORT=8080
```

The example URL and model above are placeholders. Replace them with values from the provider you actually use. Set `LLM_TIMEOUT_SECONDS` between 5 and 120 seconds (default 35) to control how long the bot waits for a chat completion before returning a timeout error. Set `MEMORY_MAX_TURNS` between 1 and 1,000 (default 100) to cap saved conversation turns for each individual user in each chat. Older turns beyond that limit are automatically deleted when a new turn is saved. For a hosted deployment, add these as environment variables in the hosting service's secret/environment settings instead of uploading a `.env` file. The app reads the platform-provided `PORT` value for its health listener.

## 5. Run the application

Use Python 3.12:

```bash
python -m pip install -e .
python -m app
```

The process must stay running for the bot to receive updates. When health checks are enabled, the app also serves `GET /healthz` on `0.0.0.0:$PORT` (default `8080`). It returns 503 until Telegram authentication succeeds and 200 afterward. Set `HEALTHCHECK_ENABLED=false` to disable this listener.

GitHub Actions in this repository runs lint and tests; it is not a permanent bot host. GitHub repository Actions secrets are available only to workflows and do not automatically become environment variables in a separate hosting service.

## 6. Optional memory

Keep `MEMORY_ENABLED=false` unless you deliberately want persistent conversation memory. If enabled, each person must separately run `/remember on` in each chat. `/remember off` and `/forget` remove that person's saved turns for that chat. The retention limit is separate from the AI context window: by default, at most 100 turns are stored per user/chat, while only the most recent six turns are normally supplied as context.

## 7. Verify in Telegram

1. Start the bot with `python -m app` or your hosting service's start command.
2. Confirm `/healthz` returns HTTP 200 after startup.
3. Open the bot's Telegram chat and send `/start`.
4. Send a normal text message to test the AI provider.
5. Send `/status` as the configured owner. It reports `placeholder only` for the local stub and `configured` only when the OpenAI-compatible settings are present.

A configured provider does not guarantee that its API key, model, quota, or network connection works. Send a test message to verify a real response.

## Optional voice-message transcription

Voice transcription is disabled by default. To enable it:

1. Set `VOICE_ENABLED=true`.
2. Set `STT_MODEL` to a transcription model supported by your configured endpoint. The default is `whisper-large-v3-turbo`.
3. Set `STT_API_KEY`, or reuse `LLM_API_KEY` if the same provider key supports transcription.
4. Restart the bot.
5. In a private chat, send `/voice on` to give per-chat consent.

Send a Telegram voice message of up to 90 seconds and 10 MB. The bot transcribes it and sends the transcript to the configured chat model. Use `/voice off` to revoke consent. The audio is held in memory for processing and is not saved to disk by the application; it is transmitted to the configured transcription provider. Read [the voice privacy notes](../app/voice/README.md) before enabling this feature.

## Optional text-to-speech audio replies

TTS is disabled by default. To enable it:

1. Confirm the provider supports the OpenAI-compatible `POST /audio/speech` endpoint.
2. Set `TTS_ENABLED=true`.
3. Set `TTS_BASE_URL` to its API base URL. Leave blank to reuse `LLM_BASE_URL`.
4. Set `TTS_API_KEY`, or reuse `LLM_API_KEY` if supported by that provider.
5. Set `TTS_MODEL` and `TTS_VOICE` to the exact values supported by that provider.
6. Keep `TTS_FORMAT=mp3`.
7. Restart the bot and send `/tts on` in a private chat.

Use `/tts off` to stop audio replies. Text remains available if speech generation fails. The bot sends MP3 audio only in private chats and only after that person opts in. It sends at most 1,200 characters to the speech endpoint per reply. The generated audio is held in memory and is not written to the bot's disk.

The assistant's response text is transmitted to the TTS provider. Check the provider's pricing, model support, retention, and privacy terms. Chat or transcription support does not guarantee TTS support.
