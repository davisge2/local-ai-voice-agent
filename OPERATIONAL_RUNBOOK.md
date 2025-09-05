# Operational Runbook - Local AI Voice Agent

## Quick Start (End User)

### First Launch
1. **Extract** the application to your desired location
2. **Run** `LocalAIAgent.exe`
3. **Initialize** → Click "Initialize" button (loads AI models)
4. **Configure** → Set your email in Configuration tab
5. **Test** → Click "Push-to-talk" → speak → verify response

### Daily Usage
- **Voice Interaction**: Push-to-talk button → speak → AI responds
- **Appointments**: Say "Book me Tuesday at 3pm" → automatic scheduling
- **Daily Reports**: Click "Email today's transcript" before closing

## OAuth Setup (One-Time)

### Google Calendar & Gmail
1. **Get credentials.json**:
   - Visit [Google Cloud Console](https://console.cloud.google.com/)
   - Create project → Enable Calendar API & Gmail API  
   - Create OAuth 2.0 credentials (Desktop Application)
   - Download as `credentials.json`

2. **Place file**: Put `credentials.json` next to LocalAIAgent.exe
3. **Authenticate**: Click "Google Calendar OAuth..." → browser opens → sign in
4. **Tokens saved**: Future launches use stored authentication

### Microsoft Outlook
1. **Register app**:
   - Visit [Azure Portal](https://portal.azure.com/) → App Registrations
   - New registration → "Personal Microsoft accounts" supported
   - Note the Application (client) ID

2. **Configure permissions**:
   - API Permissions → Add: `Calendars.ReadWrite`, `Mail.Send`, `offline_access`
   - Grant admin consent if required

3. **Authenticate**: Configuration tab → Enter Client ID → "Outlook OAuth..." → browser opens → sign in

## File Locations (Windows)

### Application Data
- **Database & Config**: `%APPDATA%\LocalAIAgent\`
- **Logs**: `%APPDATA%\LocalAIAgent\logs\agent.log` (rotated, 5MB max)
- **Tokens**: `%APPDATA%\LocalAIAgent\tokens\`

### Application Files
- **Executable**: Wherever you extracted LocalAIAgent.exe
- **Models**: Bundled inside the application
- **OAuth Credentials**: `credentials.json` next to the .exe

## Privacy & Security

### What Stays Local (100% Offline)
- **Speech Recognition**: Vosk engine processes voice locally
- **AI Responses**: llama.cpp runs entirely on your computer
- **Text-to-Speech**: Windows SAPI5 (built-in voices)
- **All Conversation Data**: Stored in local SQLite database

### What Uses Internet (OAuth Only)
- **Calendar Operations**: Direct to Google/Microsoft APIs only
- **Email Sending**: Direct to Gmail API/Microsoft Graph only
- **No Third Parties**: Your data never goes to external services

### Security Features
- **OAuth 2.0**: Modern authentication (no passwords stored)
- **Token Encryption**: Stored securely in user profile
- **Local Processing**: AI never sends data to cloud services
- **Log Rotation**: Prevents disk space issues

## Configuration Options

### Write Targets (Configuration Tab)
- **Auto**: Use whichever calendar service is connected (prefers Google)
- **Google**: Write events only to Google Calendar
- **Outlook**: Write events only to Microsoft Calendar  
- **Both**: Create events in both calendars (use carefully to avoid duplicates)

### AI Assistant Prompt
- Customize the AI's personality and responses
- Default: Professional business assistant
- Supports multi-line prompts with specific instructions

## Troubleshooting

### Voice Issues
**Problem**: No voice input detected
- **Solution**: Check microphone permissions in Windows Settings
- **Test**: Windows Sound Settings → Recording → verify default microphone

**Problem**: No speech output  
- **Solution**: Verify default playbook device in Windows Sound Settings
- **Test**: Other Windows apps can play sound

**Problem**: Poor transcription accuracy
- **Solution**: Speak clearly, reduce background noise
- **Alternative**: Try different Vosk model (larger = more accurate)

### Calendar Issues
**Problem**: "Time not available" when scheduling
- **Solution**: Check free/busy in actual calendar apps
- **Verification**: Manual check of Google/Outlook calendars

**Problem**: OAuth authentication fails
- **Solution**: Check internet connection, re-run OAuth setup
- **Alternative**: Use ICS email fallback (automatic)

**Problem**: Events not appearing in calendar
- **Solution**: Verify Write Target setting matches your preference
- **Check**: Configuration tab → Write target dropdown

### Performance Issues
**Problem**: Slow AI responses
- **Check**: Logs show auto-tuning parameters
- **Info**: Lower-spec machines use smaller context automatically
- **Solution**: Close other resource-intensive applications

**Problem**: High memory usage
- **Expected**: AI models use 4-8GB RAM (normal for local LLM)
- **Solution**: Restart application if memory grows over time

### Email Issues  
**Problem**: Daily transcript not sending
- **Check**: OAuth tokens valid (re-authenticate if needed)
- **Fallback**: App creates .eml file you can open in any email client
- **Verify**: Owner email address set correctly in Configuration

## Maintenance

### Regular Tasks (Weekly)
- **Log Review**: Check `%APPDATA%\LocalAIAgent\logs\` for any errors
- **Token Refresh**: OAuth tokens auto-refresh; manual re-auth if issues
- **Database**: Automatically maintained (SQLite handles optimization)

### Updates
- **Application**: Replace LocalAIAgent.exe with new version
- **Models**: Replace files in models/ directory if upgrading
- **Settings**: Configuration preserved in %APPDATA%

### Backup
- **Export Config**: Copy `%APPDATA%\LocalAIAgent\` folder
- **Conversations**: Database includes all conversation history
- **Tokens**: OAuth tokens backed up with config folder

## Advanced Features

### Model Customization
- Replace `mistral-7b-instruct.Q4_K_M.gguf` with other GGUF models
- Larger models = better responses, more memory/CPU needed
- Smaller models = faster responses, lower resource usage

### Multi-Language Support
- Replace Vosk model with other language packs
- Download from [Vosk Models](https://alphacephei.com/vosk/models)
- Extract to `models/stt/` directory

### Integration Options
- **.eml Export**: Open draft emails in Outlook/Thunderbird/etc
- **ICS Files**: Import calendar invites manually if OAuth not configured
- **CSV Export**: Request enhancement for conversation analytics

## Support Resources

### Self-Service
1. **Logs**: Check `agent.log` for specific error messages
2. **Test Script**: Run `python test_structure.py` to verify setup
3. **Restart**: Close and reopen application to clear temporary issues

### Common Solutions
- **Model Loading Errors**: Verify models/ directory contains required files
- **Audio Device Issues**: Windows Sound Settings → test recording/playback
- **OAuth Expired**: Re-run OAuth setup in Configuration tab
- **Performance**: Check auto-tuning logs, close other applications

## Quick Operational Tests (5–10 minutes)

### End-to-End Verification
1. **Cold start**: Launch, click *Initialize*. Confirm "Status: Ready".
2. **Mic test**: Speak "test one two" → verify transcript & spoken reply.
3. **Appointment**: "Schedule a 30 minute meeting tomorrow at 3pm."
   - If calendars connected: event appears; no overlap allowed.
   - If not connected: owner receives email with `appt.ics`.
4. **Busy slot**: Create a calendar event manually, then repeat step 3 for same time. Expect: "Time not available."
5. **Offline mode**: Disable internet:
   - Voice/LLM/TTS still work.
   - Scheduling/transcripts fail gracefully with clear messages.
6. **Daily report**: Re-enable internet → *Email today's transcript* → verify receipt.

### Smoke Test Checklist
- [ ] Voice pipeline works without internet
- [ ] Calendar conflict detection prevents double-booking  
- [ ] ICS email fallback when calendar not connected
- [ ] Transcript email via Gmail API or Graph
- [ ] .eml fallback when no email service configured
- [ ] Graceful error messages for network issues

---

**Key Principle**: The application is designed to work fully offline for core functionality (voice + AI), with optional online features (calendar + email) that enhance but don't replace the core experience.