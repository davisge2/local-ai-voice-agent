import threading
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox, simpledialog
from datetime import datetime, timedelta
from pathlib import Path
from ics import Calendar, Event

from .ai_engine import AIEngine
from .voice_whispercpp import VoiceHandler
from .calendar_manager import CalendarManager
from .email_sender import EmailSender
from .config_manager import ConfigDB
from .util_paths import data_dir, logs_dir
from .logging_setup import setup_production_logging
from .diagnostics import create_diagnostics_bundle
from . import nlp_extract

class App:
    def __init__(self):
        # Set up production logging first
        self.logger = setup_production_logging()
        self.logger.info("Local AI Voice Agent starting up")
        
        self.db = ConfigDB()

        self.root = tk.Tk()
        self.root.title("Local AI Voice Agent — Business Edition")
        self.root.geometry("1024x720")

        self.ai = None
        self.voice = None
        self.calendar_manager = None
        self.email_sender = None
        self.is_listening = False

        self._setup_gui()

    # ------------- GUI -------------
    def _setup_gui(self):
        self.nb = ttk.Notebook(self.root)
        self.nb.pack(fill="both", expand=True)

        self.tab_main = ttk.Frame(self.nb)
        self.tab_conf = ttk.Frame(self.nb)
        self.tab_logs = ttk.Frame(self.nb)
        self.nb.add(self.tab_main, text="Voice Agent")
        self.nb.add(self.tab_conf, text="Configuration")
        self.nb.add(self.tab_logs, text="Logs & Stats")

        # Main panel
        top = ttk.Frame(self.tab_main); top.pack(fill="x", padx=8, pady=6)
        self.lbl_status = ttk.Label(top, text="Status: Not initialized"); self.lbl_status.pack(side="left")
        ttk.Button(top, text="Initialize", command=self.init_all).pack(side="right")

        ctrl = ttk.Frame(self.tab_main); ctrl.pack(fill="x", padx=8, pady=6)
        self.btn_listen = ttk.Button(ctrl, text="Push-to-talk (4s)", command=self.listen_once, state="disabled")
        self.btn_listen.pack(side="left", padx=4)

        conv = ttk.LabelFrame(self.tab_main, text="Conversation"); conv.pack(fill="both", expand=True, padx=8, pady=6)
        self.txt = scrolledtext.ScrolledText(conv, height=20, wrap="word")
        self.txt.pack(fill="both", expand=True)

        actions = ttk.Frame(self.tab_main); actions.pack(fill="x", padx=8, pady=6)
        ttk.Button(actions, text="Email today's transcript", command=self.email_report).pack(side="left", padx=4)
        ttk.Button(actions, text="Save Diagnostics", command=self.save_diagnostics).pack(side="left", padx=4)

        # Config panel
        cf = ttk.LabelFrame(self.tab_conf, text="Business")
        cf.pack(fill="x", padx=8, pady=6)
        ttk.Label(cf, text="Owner email:").grid(row=0, column=0, sticky="w")
        self.owner_email_var = tk.StringVar(value=self.db.get("owner_email", ""))
        ttk.Entry(cf, textvariable=self.owner_email_var, width=50).grid(row=0, column=1, padx=6, pady=4)

        ttk.Label(cf, text="Write target:").grid(row=1, column=0, sticky="w")
        self.write_target_var = tk.StringVar(value=self.db.get("write_target", "auto"))
        target_combo = ttk.Combobox(cf, textvariable=self.write_target_var, values=["auto", "google", "outlook", "both"], width=15)
        target_combo.grid(row=1, column=1, padx=6, pady=4, sticky="w")

        af = ttk.LabelFrame(self.tab_conf, text="Assistant prompt")
        af.pack(fill="both", expand=False, padx=8, pady=6)
        self.prompt = scrolledtext.ScrolledText(af, height=5, width=70)
        self.prompt.insert("1.0", self.db.get("system_prompt",
            "You are a helpful business assistant."))
        self.prompt.pack(fill="x")

        inf = ttk.LabelFrame(self.tab_conf, text="Integrations")
        inf.pack(fill="x", padx=8, pady=6)
        ttk.Button(inf, text="Google Calendar OAuth…", command=self.google_oauth).pack(side="left", padx=4)
        ttk.Button(inf, text="Outlook (Graph) OAuth…", command=self.ms_oauth).pack(side="left", padx=4)
        ttk.Button(inf, text="Save Config", command=self.save_conf).pack(side="right")

        # Logs panel
        lf = ttk.LabelFrame(self.tab_logs, text="Today")
        lf.pack(fill="both", expand=True, padx=8, pady=6)
        self.txt_stats = scrolledtext.ScrolledText(lf, height=20)
        self.txt_stats.pack(fill="both", expand=True)

    def init_all(self):
        try:
            self.lbl_status.config(text="Status: Loading models…")
            self.root.update_idletasks()
            self.ai = AIEngine()
            self.voice = VoiceHandler()
            self.ai.system_prompt = self.prompt.get("1.0", "end").strip()
            
            # Initialize calendar and email systems
            write_target = self.write_target_var.get()
            self.calendar_manager = CalendarManager(write_target=write_target)
            self.email_sender = EmailSender(
                google_creds=self.calendar_manager.gmail_creds(),
                graph_account=self.calendar_manager.ms_account
            )
            
            self.btn_listen.config(state="normal")
            self.lbl_status.config(text="Status: Ready")
        except Exception as e:
            messagebox.showerror("Init error", str(e))
            self.lbl_status.config(text="Status: Error")

    # --- Integrations ---
    def google_oauth(self):
        cred = Path("credentials.json")
        if not cred.exists():
            messagebox.showinfo("Missing credentials.json",
                                "Put your Google OAuth Desktop credentials.json in the app folder.")
            return
        if self.calendar_manager:
            self.calendar_manager.google_login(cred)
        messagebox.showinfo("Google", "Google Calendar connected.")

    def ms_oauth(self):
        client_id = self.db.get("ms_client_id", "")
        if not client_id:
            # Prompt for client ID
            client_id = tk.simpledialog.askstring("Microsoft Client ID", "Enter your Azure App Client ID:")
            if client_id:
                self.db.set("ms_client_id", client_id)
            else:
                return
        
        if self.calendar_manager:
            self.calendar_manager.ms_login(client_id=client_id, client_secret=None)
        messagebox.showinfo("Outlook", "Outlook Calendar connected.")

    def save_conf(self):
        self.db.set("owner_email", self.owner_email_var.get())
        self.db.set("write_target", self.write_target_var.get())
        self.db.set("system_prompt", self.prompt.get("1.0", "end").strip())
        messagebox.showinfo("Saved", "Configuration saved.")

    # --- Voice/chat loop ---
    def listen_once(self):
        def work():
            user_text = self.voice.listen_until_silence()
            if not user_text:
                return
            self._log_line(f"User: {user_text}")

            reply = self.ai.process_query(user_text)
            self._log_line(f"AI: {reply}")
            self.voice.speak(reply)

            # Check for appointment scheduling
            if self._should_schedule_appointment(user_text) or self._should_schedule_appointment(reply):
                self._handle_appointment_scheduling(user_text, reply)
            
            self.db.save_convo("voice", user_text, reply)

        threading.Thread(target=work, daemon=True).start()

    def _should_schedule_appointment(self, text):
        return any(k in text.lower() for k in ["schedule", "appointment", "meeting", "book", "available"])

    def _handle_appointment_scheduling(self, user_input, ai_response):
        when = nlp_extract.parse_appointment(user_input) or nlp_extract.parse_appointment(ai_response)
        if not when:
            self._log_line("System: Could not parse appointment time")
            return
            
        if self.calendar_manager and self.calendar_manager.is_available(when, duration_min=60):
            ok = self.calendar_manager.schedule(
                title="Customer Consultation",
                start_dt=when,
                duration_min=60,
                description=f"Booked via Local AI Agent\n\nCustomer said: {user_input}",
            )
            if ok:
                self._log_line("System: Appointment scheduled successfully.")
                return
        
        # Fallback: generate ICS and email
        if self.email_sender:
            cal = Calendar()
            # Ensure timezone-aware datetime for ICS generation
            from datetime import timezone
            if when.tzinfo is None:
                when = when.replace(tzinfo=timezone.utc)
            ev = Event(name="Customer Consultation", begin=when, duration={"minutes": 60},
                      description=f"Booked via Local AI Agent\n\nCustomer said: {user_input}")
            cal.events.add(ev)
            ics_path = Path("appt.ics")
            ics_path.write_bytes(cal.serialize().encode("utf-8"))
            
            sent = self.email_sender.send_report(
                self.owner_email_var.get(),
                "Requested appointment (action required)",
                f"Could not auto-schedule. Please import attached .ics and confirm.\n\nUser: {user_input}\nAI: {ai_response}",
                attachments=[str(ics_path)]
            )
            if sent:
                self._log_line("System: Sent .ics invite to owner for manual confirmation.")
            else:
                self._log_line("System: Failed to email appointment request.")
        else:
            self._log_line("System: No calendar or email configured for appointment scheduling.")

    def email_report(self):
        rows = self.db.list_convos_today()
        if not rows:
            messagebox.showinfo("Report", "No conversations today.")
            return
            
        body = [f"{ts} | {caller or '-'}\nUser: {t}\nAI: {r}\n"
                f"Scheduled: {bool(appt)}  Emailed: {bool(emailed)}\n{'-'*40}"
                for ts, caller, t, r, appt, emailed in rows]
        full = "Daily Transcript\n\n" + "\n".join(body)
        to_addr = self.owner_email_var.get()
        
        if self.email_sender:
            result = self.email_sender.send_report(to_addr, "Daily AI Transcript", full)
            if result is True:
                messagebox.showinfo("Email", "Email sent successfully.")
            elif isinstance(result, Path):
                messagebox.showinfo("Email", f"Created .eml file: {result}\nOpen with your email client to send.")
            else:
                messagebox.showinfo("Email", "Failed to send email.")
        else:
            messagebox.showinfo("Email", "No email service configured.")

    def save_diagnostics(self):
        """Create and save diagnostics bundle"""
        try:
            bundle_path = create_diagnostics_bundle()
            messagebox.showinfo("Diagnostics", 
                f"Diagnostics saved to:\n{bundle_path}\n\nThis bundle contains logs and system info (no sensitive data).")
        except Exception as e:
            messagebox.showerror("Diagnostics Error", f"Failed to create diagnostics bundle:\n{e}")

    def _log_line(self, s: str):
        self.txt.insert("end", f"{datetime.now().strftime('%H:%M:%S')}  {s}\n")
        self.txt.see("end")

    def run(self):
        self.root.mainloop()

if __name__ == "__main__":
    App().run()