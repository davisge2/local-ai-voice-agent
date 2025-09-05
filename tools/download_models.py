#!/usr/bin/env python3
"""
Model Download Script for Local AI Voice Agent

Downloads the recommended models for optimal quality/performance balance.
Run this script after installing huggingface_hub[cli].

Usage:
    pip install -r requirements_hub.txt
    python tools/download_models.py [--model-choice balanced|quality|compact]
"""

import subprocess
import sys
import argparse
from pathlib import Path

# Model configurations
MODELS = {
    "balanced": {
        "llm": {
            "repo": "bartowski/Meta-Llama-3.1-8B-Instruct-GGUF",
            "filename": "Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf",
            "size": "~4.9GB",
            "description": "Meta Llama-3.1-8B-Instruct (Q4_K_M) - Recommended balanced quality/speed"
        },
        "stt": {
            "repo": "ggerganov/whisper.cpp",
            "filename": "ggml-large-v3-q5_0.bin", 
            "size": "~1.0GB",
            "description": "Whisper Large-v3 (q5_0) - High accuracy offline STT"
        }
    },
    "quality": {
        "llm": {
            "repo": "microsoft/phi-4-gguf",
            "filename": "phi-4-Q4_K_M.gguf",
            "size": "~8-9GB", 
            "description": "Microsoft Phi-4 (14B Q4_K_M) - Highest quality, larger model"
        },
        "stt": {
            "repo": "ggerganov/whisper.cpp",
            "filename": "ggml-large-v3-q5_0.bin",
            "size": "~1.0GB",
            "description": "Whisper Large-v3 (q5_0) - High accuracy offline STT"
        }
    },
    "compact": {
        "llm": {
            "repo": "TheBloke/Mistral-7B-Instruct-v0.2-GGUF",
            "filename": "mistral-7b-instruct-v0.2.Q4_K_M.gguf",
            "size": "~4.1GB",
            "description": "Mistral-7B-Instruct v0.2 (Q4_K_M) - Compact, fast model"
        },
        "stt": {
            "repo": "ggerganov/whisper.cpp", 
            "filename": "ggml-base.en-q5_0.bin",
            "size": "~45MB",
            "description": "Whisper Base English (q5_0) - Faster, smaller STT model"
        }
    }
}

def download_model(repo, filename, target_dir, description):
    """Download a model using huggingface-cli"""
    print(f"\n[DOWNLOAD] {description}")
    print(f"   Repo: {repo}")
    print(f"   File: {filename}")
    print(f"   Target: {target_dir}")
    
    target_path = Path(target_dir)
    target_path.mkdir(parents=True, exist_ok=True)
    
    cmd = [
        "hf", "download", repo, filename,
        "--local-dir", str(target_path)
    ]
    
    try:
        result = subprocess.run(cmd, check=True, capture_output=True, text=True)
        print(f"[OK] Successfully downloaded {filename}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"[ERROR] Failed to download {filename}")
        print(f"Error: {e.stderr}")
        return False

def main():
    parser = argparse.ArgumentParser(description="Download models for Local AI Voice Agent")
    parser.add_argument("--model-choice", choices=["balanced", "quality", "compact"], 
                       default="balanced", help="Choose model configuration")
    parser.add_argument("--llm-only", action="store_true", help="Download LLM model only")
    parser.add_argument("--stt-only", action="store_true", help="Download STT model only") 
    
    args = parser.parse_args()
    
    if args.llm_only and args.stt_only:
        print("Error: Cannot specify both --llm-only and --stt-only")
        sys.exit(1)
    
    config = MODELS[args.model_choice]
    
    print(f"Local AI Voice Agent - Model Downloader")
    print(f"Configuration: {args.model_choice}")
    print(f"Target directory: {Path.cwd()}")
    
    success = True
    
    # Download LLM
    if not args.stt_only:
        llm_config = config["llm"]
        print(f"\n[LLM] {llm_config['description']} ({llm_config['size']})")
        if not download_model(
            llm_config["repo"], 
            llm_config["filename"], 
            "models",
            llm_config["description"]
        ):
            success = False
    
    # Download STT
    if not args.llm_only:
        stt_config = config["stt"]
        print(f"\n[STT] {stt_config['description']} ({stt_config['size']})")
        if not download_model(
            stt_config["repo"],
            stt_config["filename"],
            "models/stt", 
            stt_config["description"]
        ):
            success = False
    
    print(f"\n{'[SUCCESS] All downloads completed successfully!' if success else '[ERROR] Some downloads failed.'}")
    
    if success:
        print(f"\nNext steps:")
        print(f"1. Run verification: python test_structure.py")
        print(f"2. Start application: python -m app.main")
        print(f"3. Build executable: python build/setup_installer.py")
    
    return 0 if success else 1

if __name__ == "__main__":
    sys.exit(main())