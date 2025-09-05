import os, pickle
from datetime import datetime, timedelta
from pathlib import Path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from O365 import Account, FileSystemTokenBackend

GOOGLE_SCOPES = [
    "https://www.googleapis.com/auth/calendar",
    "https://www.googleapis.com/auth/gmail.send"  # reuse creds for Gmail API
]
MS_SCOPES = ["Calendars.ReadWrite", "Mail.Send"]

class CalendarManager:
    def __init__(self, tokens_dir="tokens", write_target="auto"):
        self.tokens_dir = Path(tokens_dir)
        self.tokens_dir.mkdir(exist_ok=True)
        self.write_target = write_target  # "google" | "outlook" | "both" | "auto"
        self.google_service = None
        self.google_creds = None
        self.ms_account = None
        self._init_google()
        self._init_outlook()

    # --- Google ---
    def _init_google(self):
        creds = None
        token_file = self.tokens_dir / "google_token.json"
        if token_file.exists():
            creds = Credentials.from_authorized_user_file(str(token_file), GOOGLE_SCOPES)
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
            elif Path("credentials.json").exists():
                flow = InstalledAppFlow.from_client_secrets_file("credentials.json", GOOGLE_SCOPES)
                creds = flow.run_local_server(port=0)
            if creds:
                token_file.write_text(creds.to_json())
        if creds:
            self.google_creds = creds
            self.google_service = build("calendar", "v3", credentials=creds)

    # --- Outlook/Microsoft Graph via O365 ---
    def _init_outlook(self):
        client_id = os.getenv("MS_CLIENT_ID")
        client_secret = os.getenv("MS_CLIENT_SECRET")
        tenant = os.getenv("MS_TENANT_ID", None)
        if not client_id:
            return
        token_backend = FileSystemTokenBackend(token_path=str(self.tokens_dir), token_filename="o365_token.txt")
        credentials = (client_id, client_secret) if client_secret else (client_id,)
        self.ms_account = Account(credentials, tenant_id=tenant, token_backend=token_backend)
        try:
            self.ms_account.authenticate(scopes=MS_SCOPES)
        except:
            self.ms_account = None  # Auth failed, continue without

    # --- Free/busy checks across both providers ---
    def is_available(self, start_dt, duration_min=60):
        end_dt = start_dt + timedelta(minutes=duration_min)
        busy_google = False
        busy_ms = False

        if self.google_service:
            try:
                fb_body = {
                    "timeMin": start_dt.isoformat(),
                    "timeMax": end_dt.isoformat(),
                    "items": [{"id": "primary"}],
                }
                fb = self.google_service.freebusy().query(body=fb_body).execute()
                busy_google = bool(fb.get("calendars", {}).get("primary", {}).get("busy"))
            except:
                busy_google = False  # Assume free on error

        if self.ms_account and self.ms_account.is_authenticated:
            try:
                schedule = self.ms_account.schedule().get_default_calendar()
                events = list(schedule.get_events(start=start_dt, end=end_dt, include_recurring=True))
                busy_ms = len(events) > 0
            except:
                busy_ms = False  # Assume free on error

        return not (busy_google or busy_ms)

    def schedule(self, title, start_dt, duration_min=60, description=None, attendees=None):
        end_dt = start_dt + timedelta(minutes=duration_min)
        did_google = did_ms = False

        target = self.write_target
        if target == "auto":
            # prefer provider that is configured; if both, default Google
            target = "google" if self.google_service else ("outlook" if self.ms_account else "none")

        if target in ("google", "both") and self.google_service:
            try:
                event = {
                    "summary": title,
                    "description": description or "",
                    "start": {"dateTime": start_dt.isoformat()},
                    "end": {"dateTime": end_dt.isoformat()},
                    "attendees": [{"email": a} for a in (attendees or [])],
                }
                self.google_service.events().insert(calendarId="primary", body=event).execute()
                did_google = True
            except:
                pass  # Failed to create Google event

        if target in ("outlook", "both") and self.ms_account and self.ms_account.is_authenticated:
            try:
                cal = self.ms_account.schedule().get_default_calendar()
                ev = cal.new_event()
                ev.subject = title
                ev.start = start_dt
                ev.end = end_dt
                if description: 
                    ev.body = description
                if attendees:
                    for a in attendees:
                        ev.attendees.add(a)
                ev.save()
                did_ms = True
            except:
                pass  # Failed to create Outlook event

        return did_google or did_ms

    def gmail_creds(self):
        return self.google_creds  # for Gmail API
    
    # Legacy methods for backward compatibility
    def google_login(self, credentials_json_path: Path) -> None:
        # Manual trigger for OAuth if needed
        self._init_google()
    
    def ms_login(self, client_id: str, client_secret=None, tenant_id=None) -> None:
        # Manual trigger for OAuth if needed  
        os.environ["MS_CLIENT_ID"] = client_id
        if client_secret:
            os.environ["MS_CLIENT_SECRET"] = client_secret
        if tenant_id:
            os.environ["MS_TENANT_ID"] = tenant_id
        self._init_outlook()