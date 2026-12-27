# Architecture

## Runtime flow

Telegram update -> aiogram router -> command/message handler -> AI provider interface -> response.

Memory is a separate service boundary. Its key includes both chat ID and user ID so one person's context cannot accidentally bleed into another group. Persistent memory remains disabled until explicit opt-in and a storage implementation are reviewed.

## Modules

- core: typed environment configuration and logging
- telegram: Bot API lifecycle and update handlers
- ai: provider-neutral protocol and local placeholder
- memory: scope key and consent policy
- voice: supported voice-message boundary only
- tests: deterministic unit tests

## Non-goals for this foundation

- No personal-account userbot or session-string login.
- No pretending the assistant is a human.
- No claim of joining or speaking in Telegram group calls through Bot API.
- No always-on hosting through GitHub Actions.
