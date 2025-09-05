import time, json, queue, os, sys
import numpy as np
import sounddevice as sd
import pyttsx3
import webrtcvad
from vosk import Model, KaldiRecognizer

class VoiceHandler:
    def __init__(self, vosk_model_dir="models/stt/vosk-model-small-en-us-0.15", sample_rate=16000):
        # Resolve model path both in dev & PyInstaller modes
        base_dir = getattr(sys, "_MEIPASS", os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
        model_path = os.path.join(base_dir, vosk_model_dir)
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Vosk model folder missing: {model_path}")
            
        self.sample_rate = sample_rate
        self.vad = webrtcvad.Vad(2)  # 0..3 (aggressiveness)
        self.model = Model(model_path)  # offline STT
        self.rec = KaldiRecognizer(self.model, self.sample_rate)
        self.tts = pyttsx3.init()  # uses SAPI5 on Windows
        self.tts.setProperty("rate", 180)

    def listen_until_silence(self, max_seconds=12, silence_ms=800, frame_ms=30):
        """Capture a single utterance using VAD (no fixed timers)."""
        block = int(self.sample_rate * frame_ms / 1000)
        silence, voiced = 0, False
        buf = bytearray()

        with sd.RawInputStream(samplerate=self.sample_rate, blocksize=block, channels=1, dtype="int16") as stream:
            start = time.time()
            while True:
                data, _ = stream.read(block)
                is_speech = self.vad.is_speech(data, self.sample_rate)
                buf.extend(data)
                if is_speech:
                    voiced, silence = True, 0
                else:
                    silence += frame_ms
                if (voiced and silence >= silence_ms) or (time.time() - start >= max_seconds):
                    break

        # offline transcription
        self.rec.AcceptWaveform(bytes(buf))
        text = json.loads(self.rec.FinalResult()).get("text", "").strip()
        return text or None

    def speak(self, text: str):
        self.tts.say(text)
        self.tts.runAndWait()

    # Keep backward compatibility
    def transcribe_once(self, seconds=4) -> str:
        return self.listen_until_silence(max_seconds=seconds) or ""