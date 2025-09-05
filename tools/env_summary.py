import os, platform, json
from pathlib import Path
try:
    import psutil
except Exception:
    psutil = None

def main():
    info = {
        "platform": platform.platform(),
        "python": platform.python_version(),
        "cpu_count": os.cpu_count(),
        "memory_gb": round((psutil.virtual_memory().total/1024**3),2) if psutil else "unknown",
        "appdata_dir": str(Path.home()),
        "working_dir": str(Path.cwd()),
        "python_path": platform.python_implementation(),
        "architecture": platform.machine(),
    }
    print(json.dumps(info, indent=2))

if __name__ == "__main__":
    main()