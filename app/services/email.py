from app.core.celery import celery_app
from app.core.config import settings
from fastapi_mail import FastMail, MessageSchema, ConnectionConfig
from typing import List


# Email configuration
conf = ConnectionConfig(
    MAIL_USERNAME=settings.MAIL_USERNAME,
    MAIL_PASSWORD=settings.MAIL_PASSWORD,
    MAIL_FROM=settings.MAIL_FROM,
    MAIL_PORT=settings.MAIL_PORT,
    MAIL_SERVER=settings.MAIL_SERVER,
    MAIL_STARTTLS=settings.MAIL_STARTTLS,
    MAIL_SSL_TLS=settings.MAIL_SSL_TLS,
    USE_CREDENTIALS=True,
    VALIDATE_CERTS=True
)


@celery_app.task(name="app.services.email.send_notification_email")
def send_notification_email(recipient_email: str, subject: str, body: str):
    """Celery task to send notification email."""
    import asyncio
    
    async def send_mail():
        message = MessageSchema(
            subject=subject,
            recipients=[recipient_email],
            body=body,
            subtype="html"
        )
        
        fm = FastMail(conf)
        await fm.send_message(message)
    
    # Run async function in sync context
    asyncio.run(send_mail())
    
    return f"Email sent to {recipient_email}"


@celery_app.task(name="app.services.email.send_bulk_emails")
def send_bulk_emails(recipients: List[str], subject: str, body: str):
    """Celery task to send bulk emails."""
    for recipient in recipients:
        send_notification_email.delay(recipient, subject, body)
    
    return f"Queued emails for {len(recipients)} recipients"
