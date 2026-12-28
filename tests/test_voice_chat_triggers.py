from app.voice_chat.triggers import is_voice_chat_join_request


def test_supported_vc_join_phrases() -> None:
    phrases = [
        "VC AI",
        "vc ai join",
        "Hey AI, VC mein aao",
        "Hey AI VC me aao",
        "AI VC mein aao",
        "AI join VC",
        "AI voice chat join karo",
    ]
    assert all(is_voice_chat_join_request(phrase) for phrase in phrases)


def test_phrase_matching_is_case_and_punctuation_insensitive() -> None:
    assert is_voice_chat_join_request("HEY AI!!! VC MEIN AAO")
    assert is_voice_chat_join_request("  vc   ai  ")


def test_unrelated_messages_do_not_trigger_vc_join() -> None:
    messages = [
        None,
        "",
        "Hey AI, what is the weather?",
        "AI is useful for voice chat projects",
        "I joined the VC yesterday",
        "VC AI is a cool idea but don't join",
    ]
    assert not any(is_voice_chat_join_request(message) for message in messages)
