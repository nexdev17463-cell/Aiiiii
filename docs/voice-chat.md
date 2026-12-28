# Live Telegram voice-chat AI — implementation plan

## Target behavior

Aiiiii joins a group voice chat only after an explicit group command such as /vc join. While active, the voice pipeline monitors incoming group-call audio for the configured wake phrase (default: Hey AI). It only sends speech to the transcription/AI pipeline after wake-word activation, then plays the generated answer back into the same voice chat.

The Telegram Bot API identity remains responsible for ordinary group messages and commands. A separate, owner-authorized MTProto user session is the voice-chat participant. The voice participant must identify itself clearly as an AI account; do not disguise it as the owner speaking.

## Current branch status

This branch adds an optional voice-chat dependency extra using PyTgCalls with its Telethon extra; disabled-by-default settings for the user session and wake phrase; secret-safe Pydantic fields and configuration tests.

This branch does not yet join calls, process MTProto invite events, capture audio, detect wake words, transcribe utterances, or play generated audio. The phrase matcher is a tested utility only; it is not wired to the bot until a working voice-call runtime is ready. Do not set VOICE_CHAT_ENABLED=true until those runtime components and live integration tests have landed.

## Verified library surface

The current PyTgCalls project documents Telethon support and group-call streaming. Its current source exposes PyTgCalls(client) and asynchronous call operations; RecordStream(audio=True) to create an incoming audio capture stream; on_update(stream_frame(...)) callbacks with StreamFrames, whose frames contain SSRC and raw frame bytes; and play(chat_id, MediaStream(...)) for outgoing media.

References:
- https://github.com/pytgcalls/pytgcalls
- https://github.com/pytgcalls/pytgcalls/blob/master/example/external_capture/example_external.py
- https://github.com/pytgcalls/pytgcalls/blob/master/pytgcalls/types/stream/stream_frames.py
- https://github.com/pytgcalls/pytgcalls/blob/master/pytgcalls/types/stream/direction.py

The frame callback byte format and decoding behavior must be verified against the pinned PyTgCalls/NTgCalls release before feeding it to STT. Do not assume arbitrary frame bytes are WAV/PCM. An integration test must prove that a remote participant's speech produces decodable audio.

## Required runtime pipeline

1. Start the existing aiogram Bot API process unchanged.
2. When voice chat is enabled, create a Telethon TelegramClient using StringSession, TELEGRAM_API_ID, TELEGRAM_API_HASH, and TELEGRAM_STRING_SESSION; attach PyTgCalls.
3. Accept owner-controlled /vc join, /vc leave, and /vc mute commands in a group. Never auto-join every group.
4. Join only the active voice chat belonging to the triggering group or the group that invited the voice account. Display a visible listening/AI notice in the group.
5. Capture incoming audio frames. Decode to a documented PCM format and maintain a short rolling buffer in memory.
6. Detect the wake phrase locally if possible. Do not upload continuous ambient audio to a cloud STT service. After wake activation, capture a bounded utterance and send only that utterance to the configured STT provider.
7. Pass the transcript to the existing response provider, then synthesize a bounded audio response.
8. Play the response into the same call. Pause capture/transcription during playback or apply echo suppression so Aiiiii does not react to its own voice.
9. Apply per-group cooldowns, utterance time limits, queue limits, and cleanup on leave/disconnect/shutdown.
10. Do not persist raw call audio. Expose a clear stop command and an explicit notice that voice is processed.

## Required tests before enabling

- Session credentials missing/invalid: startup fails closed without printing secrets.
- No active voice chat: /vc join returns a clear message.
- Incoming speech frame decode is validated using a real test call.
- Wake phrase triggers once; unrelated speech does not trigger an AI response.
- Aiiiii's own TTS playback does not retrigger wake detection.
- /vc mute, /vc leave, bot shutdown, and runner termination stop capture and release resources.
- Multiple groups cannot share buffers, queues, or session state.
- The normal Bot API text handlers and existing CI tests continue to pass.

## Secrets and deployment

Keep TELEGRAM_API_ID, TELEGRAM_API_HASH, and TELEGRAM_STRING_SESSION in the hosting secret manager, never in Git.

The voice session is a full Telegram account credential. If it leaks, revoke active sessions in Telegram Settings > Devices. The current GitHub Actions bot runner is time-limited; a voice call disconnects when the runner stops. Use a persistent host for long-running voice chats.

Install optional dependencies with: python -m pip install -e ".[voice-chat,dev]"

Do not enable the feature merely because the package installs. A successful package install does not prove Telegram audio capture and decoding work in a real group call.
