import numpy as np
import pytest

from src.voice.noise import NoiseReducer
from src.voice.tts import TextToSpeech
from src.voice.vad import VoiceActivityDetector


class TestVAD:
    def test_detect_speech(self):
        vad = VoiceActivityDetector(threshold=0.1)
        silence = np.zeros(16000, dtype=np.float32)
        speech = np.random.randn(16000).astype(np.float32) * 0.5
        assert vad.is_speech(speech) is True
        assert vad.is_speech(silence) is False

    def test_detect_voice_activity(self):
        vad = VoiceActivityDetector(threshold=0.1)
        audio = np.random.randn(48000).astype(np.float32) * 0.3
        segments = vad.detect_voice_activity(audio)
        assert len(segments) > 0


class TestNoiseReducer:
    def test_noise_reduction_passthrough(self):
        nr = NoiseReducer("deepfilternet3")
        audio = np.random.randn(16000).astype(np.float32)
        result = nr.reduce_noise(audio)
        assert len(result) == len(audio)

    def test_noise_reduction_silence(self):
        nr = NoiseReducer("deepfilternet3")
        silence = np.zeros(16000, dtype=np.float32)
        result = nr.reduce_noise(silence)
        assert np.allclose(result, np.zeros(16000), atol=0.01)


class TestTTS:
    @pytest.mark.asyncio
    async def test_tts_generates_audio(self):
        tts = TextToSpeech("kokoro-82m")
        await tts.initialize()
        audio = await tts.speak("Hello world")
        assert len(audio) > 0
        assert audio.dtype == np.float32

    @pytest.mark.asyncio
    async def test_tts_different_voices(self):
        tts = TextToSpeech("kokoro-82m")
        await tts.initialize()
        voices = tts.list_voices()
        assert len(voices) >= 3
        assert "default" in voices
