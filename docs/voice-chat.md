# Live Telegram voice-chat AI — implementation plan

## Target behavior

Aiiiii should join a group voice chat when a member sends an explicit text trigger such as \`VC AI\` or \`Hey AI, VC mein aao\`, or when the separate voice-account identity is directly invited to the active group call.

Once connected, the voice pipeline monitors incoming call audio for the wake phrase \`Hey AI\`. Only after local wake-word detection should it capture a bounded utterance, transcribe it, generate an answer, and speak into the same call.

The Telegram Bot API identity remains responsible for ordinary group messages and commands. A separate, owner-authorized MTProto user session is the voice-chat participant. The voice participant must identify itself clearly as an AI account; do not disguise it as the owner speaking.

## Current branch status

This branch adds:
- an optional \`voice-chat\` dependency extra using PyTgCalls with its Telethon extra;
- disabled-by-default settings for the user session and wake phrase;
- secret-safe Pydantic fields and configuration tests;
- a tested utility that recognizes explicit text join phrases.

This branch does **not** yet join calls, process MTProto invite events, capture audio, detect wake words, transcribe utterances, or play generated audio. The phrase matcher is not wired to the bot until a working voice-call runtime is ready. Do not set \`VOICE_CHAT_ENABLED=true\` until those runtime components and live integration tests have landed.

## Verified library surface

The current PyTgCalls project documents Telethon support and group-call streaming. Its source exposes \`PyTgCalls(client)\`, \`RecordStream(audio=True)\` for incoming audio capture, \`on_update(stream_frame(...))\` callbacks with \`StreamFrames\` frame bytes, and outgoing media playback. The exact audio-frame format and decoding behavior must be verified against the pinned release before using it for wake-word detection.

References:
- https://pypi.org/project/py-tgcalls/
- https://github.com/pytgcalls/pytgcalls
- https://github.com/pytgcalls/pytgcalls/blob/master/example/external_capture/example_external.py
- https://github.com/pytgcalls/pytgcalls/blob/master/pytgcalls/types/stream/stream_frames.py

Do not assume arbitrary callback frame bytes are WAV/PCM. An integration test must prove that a remote participant's speech produces correctly decoded audio.

## Required runtime pipeline

1. Start the existing aiogram Bot API process unchanged.
2. When voice chat is enabled, create a Telethon \`TelegramClient\` using \`StringSession\`, \`TELEGRAM_API_ID\`, \`TELEGRAM_API_HASH\`, and \`TELEGRAM_STRING_SESSION\`; attach PyTgCalls.
3. Accept explicit group text triggers (\`VC AI\`, \`Hey AI, VC mein aao\`) from members and a verified direct-invite event for the voice-account identity. Do not auto-join unrelated calls or groups.
4. Join only the active voice chat belonging to the triggering group or the group that invited the voice account. Display a visible listening/AI notice in the group.
5. Provide \`/vc leave\` and \`/vc mute\` controls. Joining is request-driven, not owner-only.
6. Capture incoming audio frames. Decode them to a documented PCM format and maintain a short rolling buffer in memory.
7. Detect the wake phrase locally if possible. Do not upload continuous ambient audio to a cloud STT service. After wake activation, capture a bounded utterance and send only that utterance to the configured STT provider.
8. Pass the transcript to the existing response provider, then synthesize a bounded audio response.
9. Play the response into the same call. Pause capture/transcription during playback or apply echo suppression so Aiiiii does not react to its own voice.
10. Apply per-group cooldowns, utterance time limits, queue limits, and cleanup on leave/disconnect/shutdown.
11. Do not persist raw call audio. Expose a clear stop command and an explicit notice that voice is processed.

## Required tests before enabling

- Session credentials missing/invalid: startup fails closed without printing secrets.
- No active voice chat for the detected text trigger or invite: return a clear message.
- Incoming speech frame decoding is validated using a real test call.
- Wake phrase triggers once; unrelated speech does not trigger an AI response.
- Aiiiii's own TTS playback does not retrigger wake detection.
- \`/vc mute\`, \`/vc leave\`, bot shutdown, and runner termination stop capture and release resources.
- Multiple groups cannot share buffers, queues, or session state.
- The normal Bot API text handlers and existing CI tests continue to pass.

## Secrets and deployment

Keep these in the hosting secret manager, never in Git:
- \`TELEGRAM_API_ID\`
- \`TELEGRAM_API_HASH\`
- \`TELEGRAM_STRING_SESSION\`

The voice session is a full Telegram account credential. If it leaks, revoke active sessions in Telegram Settings > Devices. The current GitHub Actions bot runner is time-limited; a voice call disconnects when the runner stops. Use a persistent host for long-running voice chats.

Install optional dependencies with:

\`\`\`bash
python -m pip install -e ".[voice-chat,dev]"
\`\`\`

Do not enable the feature merely because the package installs. A successful package install does not prove Telegram audio capture and decoding work in a real group call.
