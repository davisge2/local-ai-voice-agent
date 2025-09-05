import os
import sys
import logging
from llama_cpp import Llama

try:
    import psutil
    _has_psutil = True
except ImportError:
    _has_psutil = False

logger = logging.getLogger("agent.ai_engine")

class AIEngine:
    def __init__(self, model_filename="Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf", ctx=None, n_threads=None):
        # Resolve model path both in dev & PyInstaller modes
        base_dir = getattr(sys, "_MEIPASS", os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
        model_path = os.path.join(base_dir, "models", model_filename)
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"LLM model missing at {model_path}")

        # Auto-tune based on system specs
        cpu_count = os.cpu_count() or 4
        if _has_psutil:
            mem_gb = psutil.virtual_memory().total / (1024**3)
        else:
            mem_gb = 8  # conservative fallback
            
        if n_threads is None:
            n_threads = min(cpu_count, 8)  # cap for responsiveness
        if ctx is None:
            ctx = 2048 if mem_gb < 16 else 4096  # smaller context on <16 GB
            
        logger.info(f"Auto-tuning: {cpu_count} CPUs, {mem_gb:.1f}GB RAM -> {n_threads} threads, {ctx} context")

        # Initialize llama.cpp once
        self.llm = Llama(model_path=model_path, n_ctx=ctx, n_threads=n_threads, verbose=False)
        self.history = []
        self.system_prompt = (
            "You are a professional AI assistant for a local business. If asked to book, "
            "confirm details, check availability via the calendar manager, then summarize next steps."
        )
        
        logger.info(f"AI engine initialized with model: {model_filename}")

    def process_query(self, user_text: str) -> str:
        self.history.append({"role": "user", "content": user_text})
        # Trim context
        self.history = self.history[-20:]

        messages = [{"role": "system", "content": self.system_prompt}, *self.history]
        out = self.llm.create_chat_completion(messages=messages, max_tokens=256, temperature=0.6)
        reply = out["choices"][0]["message"]["content"]
        self.history.append({"role": "assistant", "content": reply})
        return reply