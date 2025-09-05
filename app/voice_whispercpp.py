import wave, tempfile, time, os, sys, logging
import sounddevice as sd
import numpy as np
import webrtcvad
from pathlib import Path
from pywhispercpp.model import Model

logger = logging.getLogger("agent.voice_handler")

class VoiceHandler:
    def __init__(self, model_path=None, sample_rate=16000):
        self.sample_rate = sample_rate
        self.vad = webrtcvad.Vad(2)  # 0..3; 2=balanced
        
        # Default model path with PyInstaller support
        if model_path is None:
            base_dir = getattr(sys, "_MEIPASS", os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
            model_path = os.path.join(base_dir, "models", "stt", "ggml-large-v3-q5_0.bin")
        
        mp = Path(model_path)
        if not mp.exists():
            raise FileNotFoundError(f"Whisper model not found: {mp}")
        
        # Load model (local path) — pywhispercpp will NOT download if path is given
        logger.info(f"Loading Whisper model: {mp}")
        self.model = Model(str(mp), print_progress=False)
        
        # Initialize TTS
        import pyttsx3
        self.tts = pyttsx3.init()
        self.tts.setProperty("rate", 180)
        
        logger.info("Whisper voice handler initialized")

    def _record_until_silence(self, max_sec=12, frame_ms=30, tail_silence_ms=800):
        """Record audio using VAD until silence detected"""
        block = int(self.sample_rate * frame_ms / 1000)
        silence_ms = 0
        voiced = False
        chunks = []
        
        try:
            with sd.RawInputStream(samplerate=self.sample_rate, blocksize=block, channels=1, dtype="int16") as stream:
                start = time.time()
                while True:
                    data, _ = stream.read(block)
                    chunks.append(data)
                    if self.vad.is_speech(data, self.sample_rate):
                        voiced = True
                        silence_ms = 0
                    else:
                        silence_ms += frame_ms
                    if (voiced and silence_ms >= tail_silence_ms) or (time.time()-start >= max_sec):
                        break
            return b"".join(chunks)
        except Exception as e:
            logger.error(f"Audio recording failed: {e}")
            return b""

    def listen_until_silence(self, max_seconds=12) -> str:
        """Main method for speech recognition - compatible with existing interface"""
        pcm = self._record_until_silence(max_sec=max_seconds)
        if not pcm:
            return ""
            
        try:
            # Create temporary WAV file for whisper.cpp
            with tempfile.NamedTemporaryFile(delete=False, suffix=".wav") as f:
                with wave.open(f.name, "wb") as wf:
                    wf.setnchannels(1)
                    wf.setsampwidth(2)  # int16
                    wf.setframerate(self.sample_rate)
                    wf.writeframes(pcm)
                wav_path = f.name
            
            # Transcribe locally (English)
            logger.debug("Transcribing audio with Whisper")
            segments = self.model.transcribe(wav_path, language="en")
            text = " ".join(seg.text.strip() for seg in segments).strip()
            
            # Clean up temp file
            try:
                os.unlink(wav_path)
            except:
                pass
                
            logger.debug(f"Transcription result: {text[:50]}...")
            return text or ""
            
        except Exception as e:
            logger.error(f"Whisper transcription failed: {e}")
            return ""

    def speak(self, text: str):
        """Text-to-speech using Windows SAPI5"""
        try:
            self.tts.say(text)
            self.tts.runAndWait()
        except Exception as e:
            logger.error(f"TTS failed: {e}")

    # Legacy compatibility methods
    def transcribe_once(self, seconds=4) -> str:
        """Legacy method for backward compatibility"""
        return self.listen_until_silence(max_seconds=seconds)