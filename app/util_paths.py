from pathlib import Path
import os
from appdirs import user_data_dir

APP_NAME = "LocalAIAgent"
APP_AUTHOR = "YourCompany"

def data_dir() -> Path:
    p = Path(user_data_dir(APP_NAME, APP_AUTHOR))
    p.mkdir(parents=True, exist_ok=True)
    return p

def logs_dir() -> Path:
    p = data_dir() / "logs"
    p.mkdir(exist_ok=True)
    return p

def tokens_dir() -> Path:
    p = data_dir() / "tokens"
    p.mkdir(exist_ok=True)
    return p

def models_dir() -> Path:
    # For PyInstaller runtime, bundle under _MEIPASS
    base = Path(getattr(__import__('sys'), '_MEIPASS', Path.cwd()))
    return base / "models"