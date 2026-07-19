"""
email_service.py
-----------------
Sends email via SMTP over SSL. Credentials always come from config
(environment variables), never from user speech input, so a voice
command can never leak or overwrite the account password.

PRIVACY NOTE: sending email is a "sensitive action" -- the GUI layer is
responsible for getting explicit user confirmation before calling
send_email(), regardless of how the request was phrased.
"""

from __future__ import annotations

import smtplib
import ssl
from email.message import EmailMessage

import config


def send_email(to_address: str, subject: str, body: str) -> str:
    if not config.EMAIL_ADDRESS or not config.EMAIL_APP_PASSWORD:
        return (
            "Email isn't set up yet. Add EMAIL_ADDRESS and EMAIL_APP_PASSWORD "
            "to your .env file (use an app password, not your real password)."
        )

    if "@" not in to_address:
        return f"'{to_address}' doesn't look like a valid email address."

    message = EmailMessage()
    message["From"] = config.EMAIL_ADDRESS
    message["To"] = to_address
    message["Subject"] = subject or "(no subject)"
    message.set_content(body or "")

    context = ssl.create_default_context()
    try:
        with smtplib.SMTP_SSL(config.SMTP_SERVER, config.SMTP_PORT, context=context) as server:
            server.login(config.EMAIL_ADDRESS, config.EMAIL_APP_PASSWORD)
            server.send_message(message)
    except smtplib.SMTPAuthenticationError:
        return "Email login failed. Double-check your EMAIL_ADDRESS and app password."
    except smtplib.SMTPException as exc:
        return f"The email couldn't be sent: {exc}"
    except OSError as exc:
        return f"Couldn't connect to the mail server: {exc}"

    return f"Email sent to {to_address}."
