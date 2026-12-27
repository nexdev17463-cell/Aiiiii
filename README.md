# Aiiiii — Telegram AI Companion

A transparent, owner-managed Telegram AI assistant scaffold. The assistant identifies itself as AI, responds only through Telegram's supported Bot API, and keeps group/member memory isolated by Telegram IDs.

## Current stage

This repository contains the **project foundation**, not a deployed or always-on bot. The first milestone is configuration, a clean async application layout, memory boundaries, and CI checks.

## Important platform boundary

Telegram Bot API bots can receive and send messages, handle commands, and process supported media. A Bot API bot cannot join a Telegram group voice chat as a normal participant and speak into it. Voice-chat participation would require a separately reviewed, explicitly disclosed integration and must not impersonate a human account. This scaffold does not automate personal accounts or hide the assistant's AI identity.

## Architecture

- `app/core`: settings, logging, lifecycle
- `app/telegram`: Bot API setup and handlers
- `app/ai`: provider-neutral response interface
- `app/memory`: consent-aware, group-scoped memory contracts
- `app/voice`: supported voice-message processing boundary; no group-call claims
- `tests`: unit tests
- `.github/workflows`: CI on push and pull request

## Quick start

1. Use Python 3.12.
2. Copy `.env.example` to `.env`.
3. Put your Telegram bot token in `TELEGRAM_BOT_TOKEN`. Never commit secrets.
4. Install with `pip install -e ".[dev]"`.
5. Run `python -m app`.

For groups, add the bot and use `@BotUsername your message` or reply to one of its messages. It intentionally does not answer every group message.

The initial response engine is a safe local placeholder. For an OpenAI-compatible provider, set `LLM_PROVIDER=openai-compatible`, `LLM_BASE_URL`, `LLM_MODEL`, and store the key in `LLM_API_KEY` (locally in `.env`, or in GitHub / deployment secrets). Never commit keys. The provider adapter uses the standard `/chat/completions` route.

## Configuration

See `.env.example`. `OWNER_TELEGRAM_ID` restricts owner-only commands. The bot must still be added to a group and granted only the permissions it needs.

## Development

```bash
python -m pytest
python -m ruff check .
```

## Privacy defaults

- Use Telegram numeric IDs as stable keys; usernames and display names can change.
- Keep memory separated by chat and user.
- Do not store voice recordings by default.
- Provide clear opt-in/opt-out and deletion controls before persistent memory is enabled.
- Never put tokens, API keys, session strings, or personal data in source control.

## Roadmap

1. Foundation + CI (this commit)
2. Telegram commands, owner authorization, health/status
3. Provider adapter + safe conversational replies
4. Consent-based memory store and per-chat isolation
5. Supported voice-message transcription
6. Deployment configuration and operational checks
