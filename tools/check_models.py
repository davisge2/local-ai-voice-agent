from pathlib import Path
import hashlib, sys

# Expected model files - update paths based on your chosen models
MODELS = [
    # LLM models (choose one)
    "models/Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf",      # Recommended balanced
    # "models/phi-4-Q4_K_M.gguf",                          # Quality-first
    # "models/mistral-7b-instruct-v0.2.Q4_K_M.gguf",      # Lighter fallback
    
    # STT models (choose one)
    "models/stt/ggml-large-v3-q5_0.bin",                   # Whisper Large-v3 (recommended)
    # "models/stt/vosk-model-small-en-us-0.15/README",     # Legacy Vosk support
]

def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1<<20), b""):
            h.update(chunk)
    return h.hexdigest()

if __name__ == "__main__":
    missing = False
    for p in MODELS:
        fp = Path(p)
        if not fp.exists():
            print(f"[ERR] Missing: {p}")
            missing = True
            continue
        if fp.is_file():
            print(f"[OK ] {p}  sha256={sha256(fp)}")
        else:
            print(f"[OK ] {p}  (dir present)")
    sys.exit(1 if missing else 0)