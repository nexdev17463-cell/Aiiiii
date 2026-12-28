# Deployment guide

Aiiiii is a long-running Telegram polling process. Deploy it on a host that supports persistent background web services, outbound HTTPS requests, environment variables/secrets, and automatic restarts. A static website host or GitHub Pages cannot run this Python bot process. GitHub Actions in this repository is CI, not 24/7 hosting.

## Runtime requirements

- Python 3.12
- A persistent service/process (not a short-lived request function)
- Outbound HTTPS access to Telegram and your configured AI provider
- Persistent writable storage if you want SQLite consent and memory data to survive restarts

## Build and start

Use these commands in the hosting service:

**Build/install command**

```bash
python -m pip install .
```

**Start command**

```bash
python -m app
```

Set the service's runtime to Python 3.12. Configure automatic restart on process failure and use a single running instance: Telegram long polling should not be started by multiple replicas with the same bot token.

## Required environment variables

Set these in the host's private environment/secrets panel. Do not commit a `.env` file or paste secrets into logs.

- `TELEGRAM_BOT_TOKEN`: token from BotFather
- `OWNER_TELEGRAM_ID`: your numeric Telegram user ID
- `LLM_PROVIDER`: `openai-compatible` for a real compatible provider; `local` is only a placeholder
- `LLM_BASE_URL`, `LLM_MODEL`, `LLM_API_KEY`: exact endpoint, model ID, and key supported by your provider

Keep optional features disabled until configured and reviewed:

- `MEMORY_ENABLED=false`
- `VOICE_ENABLED=false`
- `TTS_ENABLED=false`

See [setup.md](setup.md) for provider setup and optional feature configuration.

## HTTP health check

The process starts a small HTTP server on `0.0.0.0:$PORT` (default port `8080`). Configure the hosting platform's health check as:

- Path: `/healthz`
- Port: the service's assigned `PORT` (or `8080` if none is assigned)
- Expected success: HTTP `200`

The endpoint returns HTTP `503` while the app is starting or before Telegram authentication succeeds, then HTTP `200` with a minimal JSON status. It contains no credentials or user data. Set `HEALTHCHECK_ENABLED=false` only if the host does not support an HTTP port and you do not need its HTTP health probe.

This is a process/Telegram-startup check, not an end-to-end AI test. It does not prove that the AI provider has quota, that a model is available, or that a user can receive a response. Use the owner-only Telegram `/status` command for configuration and database diagnostics, then send a real test message.

## Storage and restart behavior

The default SQLite database is `./data/aiiiii.db`. Attach a persistent disk and keep the same database path if your host supports persistent disks. Without persistent storage, consent settings and any enabled memory may be lost when the instance is replaced. Back up the database securely; it contains user data.

Keep one replica for polling. Configure a restart policy for crashes and review platform logs after deployment. Do not run the bot as a GitHub Actions scheduled workflow or expect a free web-service tier to stay awake indefinitely; platform sleep, usage limits, and pricing vary.

## Deployment verification

1. Confirm the host reports the service as healthy at `/healthz`.
2. Open the bot in Telegram and send `/start`.
3. Send a text prompt and confirm a real AI response.
4. As the configured owner, send `/status` and `/settings`.
5. Restart the service and confirm it recovers without starting a duplicate polling process.
