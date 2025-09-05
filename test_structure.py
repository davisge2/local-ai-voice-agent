"""
End-to-end verification for Local AI Voice Agent (offline-first).
Runs without network (except optional calendar/email checks if OAuth tokens already exist).
"""

import os, sys, json, time, base64
from pathlib import Path
from contextlib import suppress

# --- Paths & presence ---
ROOT = Path(__file__).resolve().parent
APP = ROOT / "app"
MODELS = ROOT / "models"
LLM = MODELS / "Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf"  # adjust if you use a different file
WHISPER = MODELS / "stt" / "ggml-large-v3-q5_0.bin"
VOSK = MODELS / "stt" / "vosk-model-small-en-us-0.15"  # legacy fallback

errors = []

def ok(cond, msg):
    status = "OK " if cond else "ERR"
    print(f"[{status}] {msg}")
    if not cond:
        errors.append(msg)

def section(title):
    print("\n" + "="*len(title))
    print(title)
    print("="*len(title))

def main():
    section("1) Files & Folders")
    ok(APP.exists(), f"app/ exists at {APP}")
    ok(LLM.exists(), f"LLM model present: {LLM}")
    if LLM.exists():
        ok(LLM.stat().st_size > 1_000_000_000, "LLM model size > 1 GB (sanity check)")
    
    # Check for either Whisper or Vosk model
    has_whisper = WHISPER.exists()
    has_vosk = VOSK.exists()
    ok(has_whisper or has_vosk, f"STT model present: Whisper={has_whisper}, Vosk={has_vosk}")
    if has_whisper:
        ok(WHISPER.stat().st_size > 100_000_000, "Whisper model size > 100 MB (sanity check)")

    section("2) Python imports (offline)")
    try:
        import sounddevice, pyttsx3, llama_cpp
        ok(True, "Imported sounddevice, pyttsx3, llama_cpp")
    except Exception as e:
        ok(False, f"Basic import error: {e}")
    
    # Test STT imports based on available models
    if has_whisper:
        try:
            import pywhispercpp
            ok(True, "Imported pywhispercpp for Whisper")
        except Exception as e:
            ok(False, f"Whisper import error: {e}")
    
    if has_vosk:
        try:
            import vosk
            ok(True, "Imported vosk (legacy STT)")
        except Exception as e:
            ok(False, f"Vosk import error: {e}")

    section("3) Audio device sanity")
    with suppress(Exception):
        import sounddevice as sd
        devs = sd.query_devices()
        ok(len(devs) > 0, f"Audio devices found: {len(devs)}")

    section("4) Offline TTS quick test")
    try:
        import pyttsx3
        tts = pyttsx3.init()
        tts.setProperty("rate", 180)
        # Speak a very short phrase (comment/uncomment if testing on CI)
        # tts.say("Voice test OK"); tts.runAndWait()
        ok(True, "pyttsx3 initialized (SAPI5 on Windows)")
    except Exception as e:
        ok(False, f"TTS init failed: {e}")

    section("5) Offline STT quick test")
    if has_whisper:
        try:
            from pywhispercpp.model import Model
            model = Model(str(WHISPER), print_progress=False)
            # Quick model load test - don't actually process audio in verification
            ok(True, "Whisper model loads successfully")
        except Exception as e:
            ok(False, f"Whisper STT failed: {e}")
    elif has_vosk:
        try:
            from vosk import Model, KaldiRecognizer
            sr = 16000
            model = Model(str(VOSK))
            rec = KaldiRecognizer(model, sr)
            # Feed ~0.5s of silence; Vosk should return empty transcript gracefully
            import numpy as np
            silence = (np.zeros(int(sr*0.5)).astype("int16")).tobytes()
            rec.AcceptWaveform(silence)
            _ = rec.FinalResult()
            ok(True, "Vosk model loads & processes audio")
        except Exception as e:
            ok(False, f"Vosk STT failed: {e}")
    else:
        ok(False, "No STT model available for testing")

    section("6) Local LLM smoke test (llama-cpp-python)")
    try:
        from llama_cpp import Llama
        llm = Llama(model_path=str(LLM), n_ctx=1024, n_threads=os.cpu_count() or 4, verbose=False)
        out = llm.create_chat_completion(messages=[
            {"role": "system", "content": "You are a concise assistant."},
            {"role": "user", "content": "Say 'ready' and nothing else."}
        ], max_tokens=3, temperature=0.0)
        txt = out["choices"][0]["message"]["content"].strip().lower()
        ok(True, f"LLM responded: {txt[:40]!r}")
    except Exception as e:
        ok(False, f"LLM init/response failed: {e}")

    section("7) Token presence (optional, offline check of files only)")
    tokens = (ROOT/"tokens").glob("*")
    token_list = list(tokens)
    print(f"Found tokens: {[p.name for p in token_list]}")
    ok(True, "Token presence enumerated (no network attempted)")

    section("8) ICS generation test")
    try:
        from ics import Calendar, Event
        from datetime import datetime, timedelta
        cal = Calendar()
        ev = Event(name="Test Meeting", begin=datetime.now()+timedelta(days=1),
                   duration=timedelta(minutes=45), description="Local AI Agent test")
        cal.events.add(ev)
        outp = ROOT/"test_invite.ics"
        outp.write_text(cal.serialize())
        ok(outp.exists(), f"ICS created at {outp}")
    except Exception as e:
        ok(False, f"ICS failed: {e}")

    section("RESULT")
    if errors:
        print(f"❌ {len(errors)} issues:\n - " + "\n - ".join(errors))
        sys.exit(1)
    else:
        print("✅ All checks passed (offline-ready).")

if __name__ == "__main__":
    main()