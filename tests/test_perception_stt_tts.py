import pytest
from twin.perception.stt import MockSTT
from twin.perception.tts import MockTTS


def test_mock_stt_transcription():
    stt = MockSTT()
    res = stt.transcribe("hello world from twin", language="en")
    assert res.text == "hello world from twin"
    assert res.confidence >= 0.95
    assert res.words_count == 4
    assert res.duration_ms > 0

    # Test override
    stt.set_next_transcription("custom spoken command")
    res2 = stt.transcribe(b"\x00\x01\x02")
    assert res2.text == "custom spoken command"


def test_mock_tts_synthesis():
    tts = MockTTS()
    res = tts.synthesize("Hello, I am Twin.", voice_id="standard-synthetic")
    assert res.voice_id == "standard-synthetic"
    assert res.is_voice_clone is False
    assert len(res.audio_bytes) > 0
    assert res.duration_ms > 0


def test_mock_tts_prohibits_unauthorized_voice_clone():
    tts = MockTTS()
    # Unapproved voice clone attempt must raise ValueError
    with pytest.raises(ValueError, match="requires explicit consent"):
        tts.synthesize("Hello", voice_id="user-clone-redrum", allow_clone=False)

    # When explicitly authorized by policy
    res = tts.synthesize("Hello", voice_id="user-clone-redrum", allow_clone=True)
    assert res.is_voice_clone is True
