import base64
import mimetypes
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders
from pathlib import Path

def create_eml_file(to_addr, subject, body, attachments=None, output_path=None):
    """
    Create a .eml file that can be opened in any email client.
    Fallback when neither Gmail nor Graph is configured.
    """
    attachments = attachments or []
    
    msg = MIMEMultipart()
    msg["To"] = to_addr
    msg["Subject"] = subject
    msg["From"] = "Local AI Agent <localai@localhost>"
    msg.attach(MIMEText(body, "plain"))

    # Add attachments if any
    for attachment_path in attachments:
        if not Path(attachment_path).exists():
            continue
            
        ctype, encoding = mimetypes.guess_type(attachment_path)
        maintype, subtype = (ctype or "application/octet-stream").split("/", 1)
        
        with open(attachment_path, "rb") as f:
            part = MIMEBase(maintype, subtype)
            part.set_payload(f.read())
            encoders.encode_base64(part)
            part.add_header(
                "Content-Disposition", 
                f'attachment; filename="{Path(attachment_path).name}"'
            )
            msg.attach(part)

    # Write to .eml file
    if output_path is None:
        output_path = Path("email_draft.eml")
    else:
        output_path = Path(output_path)
        
    output_path.write_text(msg.as_string(), encoding="utf-8")
    return output_path