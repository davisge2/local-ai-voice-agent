# Release Notes

## v1.0.0-RC1 – 2025-01-XX

### 🚀 First GA Release Candidate
- **Offline-first AI voice agent** with local LLM inference and speech processing
- **Professional calendar integration** with Google Calendar and Microsoft Outlook
- **Smart appointment scheduling** with natural language parsing and conflict prevention
- **Email transcripts** with multiple delivery options and .eml fallback

### Core Features
- **Voice Activity Detection**: WebRTC VAD for natural conversation flow
- **Local LLM Processing**: llama.cpp with auto-tuned performance optimization
- **Offline Speech**: Vosk STT + Windows SAPI5 TTS (no cloud dependencies)
- **Calendar Integration**: OAuth 2.0 with Google Calendar and Microsoft Graph
- **Email Capabilities**: Gmail API and Microsoft Graph with .eml export fallback

### Security & Privacy
- **100% Local AI**: Speech recognition, LLM inference, and TTS run entirely offline
- **OAuth-Only Authentication**: Modern secure authentication (no password storage)
- **Per-User Data Storage**: Configuration and logs stored in user profile
- **Zero Third-Party Data**: Direct integration only with Google/Microsoft APIs

### Enterprise Features
- **Production Logging**: Rotating logs with comprehensive debugging information
- **Automatic Tuning**: CPU threads and memory context optimized per system
- **Diagnostics Export**: Support bundle generation for troubleshooting
- **Multi-Provider**: Flexible calendar targeting (Auto/Google/Outlook/Both)

### Developer & QA Tools
- **End-to-End Verification**: Comprehensive offline testing suite
- **Model Integrity Checking**: SHA256 verification for bundled models
- **Environment Diagnostics**: System information export for support
- **Operational Test Suite**: 5-minute smoke test procedures

### Installation & Packaging
- **PyInstaller Bundle**: Single-directory distribution with bundled models
- **Windows 10+ Target**: Optimized for modern Windows environments
- **Model Auto-Discovery**: Automatic detection of GGUF and Vosk models
- **User-Friendly Setup**: GUI-guided OAuth configuration

### Known Limitations
- **Windows Only**: Currently supports Windows 10+ (SAPI5 TTS requirement)
- **Models Required**: Users must provide LLM GGUF and Vosk STT models
- **Internet for Calendar/Email**: Online features require network connectivity

### Next Planned Features (v1.1.0)
- **Multi-Language Support**: Additional Vosk model support
- **Wake Word Detection**: Optional hands-free activation
- **Advanced Scheduling**: Multi-attendee and recurring appointments
- **Local Document RAG**: Business FAQ and knowledge base integration

---

## Installation

1. **Download Models**:
   - LLM: Place GGUF model in `models/` (e.g., `mistral-7b-instruct.Q4_K_M.gguf`)
   - STT: Extract Vosk model to `models/stt/vosk-model-*/`

2. **Run Verification**:
   ```bash
   python test_structure.py  # All checks should pass
   ```

3. **Launch Application**:
   ```bash
   python -m app.main  # Development mode
   # OR
   LocalAIAgent.exe    # Built executable
   ```

4. **Configure** (optional):
   - Set owner email in Configuration tab
   - Run Google/Outlook OAuth setup for calendar integration

## Support

- **Documentation**: See `OPERATIONAL_RUNBOOK.md` for detailed usage instructions
- **Troubleshooting**: Use "Save Diagnostics" button to export support bundle
- **Verification**: Run operational test suite in `OPERATIONAL_RUNBOOK.md`