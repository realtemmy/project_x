import aiosmtplib
from email.message import EmailMessage
from typing import List
from app.config import settings
from app.models.circular import Circular

async def send_email(subject: str, html_content: str, recipients: List[str] = None):
    if not recipients:
        recipients = settings.notification_recipients_list
        
    if not recipients:
        return # No recipients configured
        
    message = EmailMessage()
    message["From"] = settings.SMTP_USER
    message["To"] = ", ".join(recipients)
    message["Subject"] = subject
    message.set_content(html_content, subtype='html')

    try:
        await aiosmtplib.send(
            message,
            hostname=settings.SMTP_HOST,
            port=settings.SMTP_PORT,
            username=settings.SMTP_USER,
            password=settings.SMTP_PASSWORD,
            use_tls=True
        )
    except Exception as e:
        print(f"Failed to send email: {e}")
        # In a real app, log this properly or handle retries

async def send_new_circular_notification(circular: Circular):
    subject = f"New CBN Circular Detected: {circular.reference_number}"
    content = f"""
    <html>
        <body>
            <h2>New Circular Requires Upload</h2>
            <p><strong>Title:</strong> {circular.title}</p>
            <p><strong>Reference:</strong> {circular.reference_number}</p>
            <p><a href="{circular.source_url}">View on CBN Website</a></p>
            <p>Please manually download the PDF and upload it to the ingestion platform.</p>
        </body>
    </html>
    """
    await send_email(subject, content)

async def send_validation_failure_notice(circular: Circular, reasons: List[str]):
    subject = f"Validation Failed for Upload: {circular.reference_number}"
    reasons_html = "".join([f"<li>{r}</li>" for r in reasons])
    content = f"""
    <html>
        <body>
            <h2>Upload Validation Failed</h2>
            <p>The PDF uploaded for circular <strong>{circular.reference_number}</strong> failed validation.</p>
            <ul>{reasons_html}</ul>
            <p>Please review and re-upload.</p>
        </body>
    </html>
    """
    await send_email(subject, content)

async def send_sla_breach_alert(circular: Circular):
    subject = f"SLA Breach Alert: Circular {circular.reference_number}"
    content = f"""
    <html>
        <body>
            <h2>SLA Breach</h2>
            <p>The circular <strong>{circular.reference_number}</strong> has exceeded the SLA ({settings.SLA_HOURS} hours) for manual upload.</p>
            <p>Please action immediately.</p>
        </body>
    </html>
    """
    await send_email(subject, content)
