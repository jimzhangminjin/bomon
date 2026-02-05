import logging
import os
import smtplib
from email.message import EmailMessage
from typing import Iterable

logger = logging.getLogger(__name__)


def send_email(subject: str, body: str, to_addrs: Iterable[str]) -> bool:
    """
    Minimal SMTP mailer. Reads SMTP settings from environment:
    - SMTP_HOST (required)
    - SMTP_PORT (default 587)
    - SMTP_USER (required)
    - SMTP_PASS (required)
    - SMTP_FROM (default SMTP_USER)
    - SMTP_SSL  (true/false, default false; when false, STARTTLS is used)
    """
    host = os.getenv("SMTP_HOST")
    user = os.getenv("SMTP_USER")
    password = os.getenv("SMTP_PASS")
    if not host or not user or not password:
        logger.warning("SMTP not configured (missing host/user/pass), skip send")
        return False

    port = int(os.getenv("SMTP_PORT", "587"))
    use_ssl = os.getenv("SMTP_SSL", "false").lower() == "true"
    sender = os.getenv("SMTP_FROM", user)

    recipients = [a for a in (to_addrs or []) if a]
    if not recipients:
        logger.warning("send_email: no recipients")
        return False

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = ", ".join(recipients)
    msg.set_content(body)

    try:
        if use_ssl:
            with smtplib.SMTP_SSL(host, port, timeout=10) as smtp:
                smtp.login(user, password)
                smtp.send_message(msg)
        else:
            with smtplib.SMTP(host, port, timeout=10) as smtp:
                smtp.ehlo()
                smtp.starttls()
                smtp.login(user, password)
                smtp.send_message(msg)
        logger.info("send_email ok: to=%s subject=%s", recipients, subject)
        return True
    except Exception as e:
        logger.exception("send_email failed: %s", e)
        return False
