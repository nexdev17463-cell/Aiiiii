# Aiiiii — Telegram AI Companion

A transparent, owner-managed Telegram AI assistant scaffold. The assistant identifies itself as AI, responds through Telegram's supported Bot API, and keeps group/member memory isolated by Telegram IDs.

## Platform boundary

A standard Telegram Bot API bot cannot join a group voice chat as a normal participant and speak live into it. This repository does not automate personal accounts or conceal the assistant's AI identity. Supported voice-message processing can be added separately.

## Architecture

- `app/core`: typed settings and logging
- `app/telegram`: Bot API lifecycle, commands, private and group message routing
- `app/ai`: provider-neutral interface and OpenAI-compatible adapter
- `app/memory`: SQLite-backed, consent-based per-chat/per-user memory
- `app/voice`: documented voice-message boundary
- `tests`: unit tests
- `.github/workflows`: CI on push and pull request

## Quick start

1. Use Python 3.12.
2. Copy `.env.example` to `.env`.
3. Configure your Telegram bot token, numeric owner ID, and AI provider.
4. Install with `pip install -e ".[dev]"`.
5. Run `python -m app`.

See [the complete setup guide](docs/setup.md) for BotFather steps, provider configuration, environment variables, and verification.

Never commit `.env`, bot tokens, or AI API keys. Put deployment secrets in the hosting provider's secret manager.

For groups, add the bot and send `@BotUsername your message` or reply to one of its messages. It does not answer every group message.

## AI provider

The default `LLM_PROVIDER=local` is a placeholder and does not generate real AI answers. For an OpenAI-compatible endpoint, set:

- `LLM_PROVIDER=openai-compatible`
- `LLM_BASE_URL` (the provider's API base URL)
- `LLM_MODEL`
- `LLM_API_KEY` (secret)

The adapter calls the standard `/chat/completions` endpoint. API pricing and free-tier availability depend on the provider. Unknown provider names are rejected instead of silently falling back to the placeholder.

## Memory and privacy

Persistent memory is disabled by default. To enable it, the owner sets `MEMORY_ENABLED=true`. Each member must then run `/remember on` separately in each chat. Memory is keyed by both chat ID and user ID, so one group's context is not mixed into another. `/remember off` and `/forget` disable memory and delete that member's saved turns in that chat. Voice recordings are not stored.

## Commands

- `/start`, `/help`, `/about`: public help
- `/status`: owner-only runtime status
- `/remember on|off`: per-chat memory consent
- `/forget`: delete per-chat memory and turn it off

## Development

```bash
python -m ruff check .
python -m pytest -q
```

GitHub Actions is used for CI and temporary tests, not as a permanent 24/7 host.
