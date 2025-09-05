import base64, os, mimetypes, logging
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from googleapiclient.discovery import build
from .eml_export import create_eml_file

logger = logging.getLogger("agent.email_sender")

class EmailSender:
    def __init__(self, google_creds=None, graph_account=None):
        self.google_creds = google_creds
        self.graph_account = graph_account

    def _gmail_service(self):
        if not self.google_creds:
            return None
        return build("gmail", "v1", credentials=self.google_creds)

    def send_report(self, to_addr, subject, body, attachments=None, content_type="plain"):
        attachments = attachments or []
        sent = False

        # Prefer Gmail if available, else Graph
        svc = self._gmail_service()
        if svc:
            try:
                msg = MIMEMultipart()
                msg["To"] = to_addr
                msg["Subject"] = subject
                msg.attach(MIMEText(body, content_type))

                for path in attachments:
                    if not os.path.exists(path):
                        continue
                    ctype, encoding = mimetypes.guess_type(path)
                    maintype, subtype = (ctype or "application/octet-stream").split("/", 1)
                    with open(path, "rb") as f:
                        part = MIMEBase(maintype, subtype)
                        part.set_payload(f.read())
                        encoders.encode_base64(part)
                        part.add_header("Content-Disposition", f'attachment; filename="{os.path.basename(path)}"')
                        msg.attach(part)

                raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
                svc.users().messages().send(userId="me", body={"raw": raw}).execute()
                sent = True
                logger.info(f"Email sent via Gmail API to {to_addr}")
            except Exception as e:
                logger.error(f"Gmail send error: {e}")
                
        elif self.graph_account and self.graph_account.is_authenticated:
            try:
                data = {
                    "message": {
                        "subject": subject,
                        "body": {"contentType": "Text", "content": body},
                        "toRecipients": [{"emailAddress": {"address": to_addr}}],
                        "attachments": []
                    }
                }
                
                # Add attachments if any
                for p in attachments:
                    if os.path.exists(p):
                        with open(p, "rb") as f:
                            content = base64.b64encode(f.read()).decode("utf-8")
                            data["message"]["attachments"].append({
                                "@odata.type": "#microsoft.graph.fileAttachment",
                                "name": os.path.basename(p),
                                "contentBytes": content,
                            })
                
                conn = self.graph_account.connection
                resp = conn.post("https://graph.microsoft.com/v1.0/me/sendMail", data=data)
                sent = resp.status_code in (202, 200)
                if sent:
                    logger.info(f"Email sent via Microsoft Graph to {to_addr}")
            except Exception as e:
                logger.error(f"Graph send error: {e}")
        
        # Fallback: create .eml file if no email service configured
        if not sent:
            try:
                eml_path = create_eml_file(to_addr, subject, body, attachments)
                logger.info(f"Created .eml file: {eml_path} (no email service configured)")
                return eml_path  # Return path instead of boolean for .eml fallback
            except Exception as e:
                logger.error(f"EML fallback failed: {e}")
                return False
                
        return sent

    # Legacy methods for backward compatibility
    def send_via_gmail_api(self, to_email: str, subject: str, body_text: str) -> bool:
        return self.send_report(to_email, subject, body_text)

    def send_via_graph(self, to_email: str, subject: str, body_text: str) -> bool:
        return self.send_report(to_email, subject, body_text)