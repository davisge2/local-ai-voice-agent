# Local AI Voice Agent - Business Edition

A production-grade, local-first Windows app that provides offline AI voice interaction with calendar integration and email capabilities.

## Features

- **Offline AI**: Local LLM inference via llama.cpp (no internet required for AI responses)
- **Offline Voice**: Speech-to-text (Vosk) and text-to-speech (pyttsx3) - fully offline
- **Calendar Integration**: Google Calendar and Outlook/Microsoft 365 with OAuth 2.0
- **Email Transcripts**: Send daily conversation transcripts via Gmail API or Microsoft Graph
- **Free/Busy Checking**: Automatic conflict detection before scheduling appointments
- **GUI Interface**: Full Tkinter-based interface for configuration and monitoring
- **Privacy First**: All AI processing happens locally; only calendar/email use secure OAuth

## Quick Start

### 1. Install Dependencies

```powershell
# Create virtual environment
python -m venv venv
venv\Scripts\activate

# Install requirements
pip install -r requirements.txt
```

### 2. Download Models

**Automated Download (Recommended)**:
```powershell
# Install model downloader
pip install -r requirements_hub.txt

# Download recommended models (Llama-3.1-8B + Whisper Large-v3)
python tools/download_models.py

# Or choose configuration:
python tools/download_models.py --model-choice balanced   # Default: quality/speed balance
python tools/download_models.py --model-choice quality   # Best quality (larger models)  
python tools/download_models.py --model-choice compact   # Faster/smaller models
```

**Manual Download**:
If you prefer to download manually, you need:

**LLM Model** (place in `models/`):
- **Balanced (Recommended)**: Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf (~4.9GB)
- **Quality**: phi-4-Q4_K_M.gguf (~8-9GB) 
- **Compact**: mistral-7b-instruct-v0.2.Q4_K_M.gguf (~4.1GB)

**Speech Recognition Model** (place in `models/stt/`):
- **Primary**: Whisper Large-v3 `ggml-large-v3-q5_0.bin` (~1.0GB)
- **Legacy**: Vosk model `vosk-model-small-en-us-0.15/` (~40MB)

**Manual Commands**:
```bash
# Recommended LLM (requires Llama 3.1 license acceptance on HuggingFace)
huggingface-cli download bartowski/Meta-Llama-3.1-8B-Instruct-GGUF Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf --local-dir models --local-dir-use-symlinks False

# Recommended STT  
huggingface-cli download ggerganov/whisper.cpp ggml-large-v3-q5_0.bin --local-dir models/stt --local-dir-use-symlinks False
```

### 3. Run the Application

```powershell
python -m app.main
```

## Configuration

### Google Calendar & Gmail Setup

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing
3. Enable Google Calendar API and Gmail API
4. Create OAuth 2.0 credentials for "Desktop Application"
5. Download the credentials as `credentials.json` and place in project root
6. In the app, click "Google Calendar OAuth..." to authenticate

### Microsoft Outlook Setup

1. Go to [Azure Portal](https://portal.azure.com/) → App Registrations
2. Create a new registration with these settings:
   - Supported account types: "Accounts in any organizational directory and personal Microsoft accounts"
   - Redirect URI: `http://localhost:8080` (Web platform)
3. Note the Application (client) ID
4. Under "API Permissions", add:
   - `Calendars.ReadWrite`
   - `Mail.Send`
   - `offline_access`
5. In the app, save the client ID in config, then click "Outlook (Graph) OAuth..." to authenticate

### Business Configuration

1. Set your email address in the "Owner email" field
2. Customize the AI assistant prompt as needed
3. Click "Save Config" to persist settings

## Usage

1. Click "Initialize" to load the AI model and voice systems
2. Click "Push-to-talk (4s)" to record a voice message
3. The AI will respond and speak back to you
4. Appointment requests are automatically detected and scheduled
5. Use "Email today's transcript" to send a daily summary

## Building Executable

### Prerequisites
- Ensure models are in place (see step 2 above)
- Replace `app/assets/app_icon.ico` with a proper Windows icon file

### Build Process
```powershell
python build\setup_installer.py
```

This will:
1. Install all dependencies
2. Check that required models are present
3. Build the executable using PyInstaller
4. Output to `dist/LocalAIAgent/`

## Project Structure

```
local-ai-agent/
├── app/                      # Main application code
│   ├── main.py              # GUI application
│   ├── ai_engine.py         # Local LLM interface
│   ├── voice_handler.py     # Speech recognition & TTS
│   ├── calendar_manager.py  # Google/Outlook integration
│   ├── email_sender.py      # Email sending
│   ├── config_manager.py    # SQLite configuration
│   ├── util_paths.py        # Path utilities
│   └── assets/
│       └── app_icon.ico     # Windows icon
├── models/                   # AI models (you provide)
│   ├── *.gguf               # LLM model file
│   └── stt/                 # Speech models
│       └── vosk-model-*/    # Vosk STT model
├── build/                    # Build configuration
│   ├── LocalAIAgent.spec    # PyInstaller spec
│   └── setup_installer.py   # Build script
└── requirements.txt         # Python dependencies
```

## Privacy & Security

- **AI Processing**: 100% offline via llama.cpp
- **Voice**: Offline speech recognition (Vosk) and TTS (Windows SAPI)
- **Calendar/Email**: Only connects to official Google/Microsoft APIs using OAuth 2.0
- **No Third Parties**: Your data never goes to any third-party services
- **Local Storage**: All configuration stored locally in SQLite database

## Troubleshooting

### Model Loading Issues
- Ensure GGUF model file is in `models/` directory
- Check that Vosk model is extracted to `models/stt/vosk-model-*/`
- Verify model file permissions

### Voice Issues
- Check microphone permissions in Windows
- Ensure default audio output device is working
- Try a different Vosk model if recognition is poor

### Calendar/Email Issues
- Verify OAuth credentials are correctly configured
- Check that required API permissions are granted
- Ensure internet connection for calendar/email operations

### Build Issues
- Make sure all models are in place before building
- Use Windows Defender exclusions if antivirus interferes
- Replace placeholder icon file with actual .ico file

## License

This project framework is provided as a reference implementation. Model licenses vary:
- Mistral models: Apache 2.0
- Vosk models: Apache 2.0
- Check individual model licenses before redistribution

## Support

For issues with the framework itself, check:
1. Model file locations and formats
2. Python dependency versions
3. Windows audio/microphone settings
4. OAuth configuration in cloud consoles

The app stores logs in `%APPDATA%\LocalAIAgent\` for debugging.