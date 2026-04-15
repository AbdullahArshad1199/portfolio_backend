import logging
import smtplib
import ssl
import socket
from email.message import EmailMessage

from settings import settings

logger = logging.getLogger(__name__)


def _smtp_config_ok() -> bool:
    return bool(settings.smtp_host and settings.smtp_user and settings.smtp_password)


def send_contact_email(*, name: str, email: str, message: str, raise_on_error: bool = False) -> bool:
    """
    Sends a contact email via SMTP.
    If SMTP is not configured, we skip sending (message is still saved in DB).
    """
    if not _smtp_config_ok():
        logger.warning(
            "SMTP not configured; skipping contact email. "
            "Missing one of SMTP_HOST/SMTP_USER/SMTP_PASSWORD in backend/.env. "
            "Loaded: host=%s user=%s pass_set=%s",
            settings.smtp_host,
            settings.smtp_user,
            bool(settings.smtp_password),
        )
        return False

    to_email = settings.contact_receiver_email
    from_email = settings.smtp_from_email or settings.smtp_user

    msg = EmailMessage()
    msg["Subject"] = f"New contact message from {name}"
    msg["From"] = from_email
    msg["To"] = to_email
    # Let you hit "Reply" in your inbox and respond directly to the visitor.
    msg["Reply-To"] = email
    msg.set_content(
        "\n".join(
            [
                "You received a new contact form submission:",
                "",
                f"Name: {name}",
                f"Email: {email}",
                "",
                "Message:",
                message,
                "",
            ]
        )
    )

    context = ssl.create_default_context()
    # Gmail App Passwords are often copied with spaces for readability.
    smtp_password = (settings.smtp_password or "").replace(" ", "")

    def _send_via_starttls(host: str, port: int) -> None:
        with smtplib.SMTP(host, port, timeout=20) as server:
            server.ehlo()
            server.starttls(context=context)
            server.login(settings.smtp_user, smtp_password)
            server.send_message(msg)

    def _send_via_ssl(host: str, port: int) -> None:
        with smtplib.SMTP_SSL(host, port, context=context, timeout=20) as server:
            server.login(settings.smtp_user, smtp_password)
            server.send_message(msg)

    host = settings.smtp_host
    port = settings.smtp_port

    try:
        if settings.smtp_use_tls:
            _send_via_starttls(host, port)
        else:
            _send_via_ssl(host, port)
        return True
    except (TimeoutError, socket.timeout) as e:
        # Common on some networks/ISPs: outbound 587 is blocked.
        # For Gmail, SSL on 465 is a reliable alternative.
        fallback_port = 465
        try:
            logger.warning(
                "SMTP connect timed out (host=%s port=%s tls=%s). Retrying with SMTP_SSL on port %s.",
                host,
                port,
                settings.smtp_use_tls,
                fallback_port,
            )
            _send_via_ssl(host, fallback_port)
            return True
        except Exception:
            logger.exception(
                "Failed to send contact email via SMTP after timeout fallback (host=%s port=%s tls=%s user=%s to=%s from=%s). "
                "If you're on a restricted network, set SMTP_PORT=465 and SMTP_USE_TLS=false in backend/.env.",
                host,
                port,
                settings.smtp_use_tls,
                settings.smtp_user,
                to_email,
                from_email,
            )
            if raise_on_error:
                raise
            return False
    except Exception:
        logger.exception(
            "Failed to send contact email via SMTP (host=%s port=%s tls=%s user=%s to=%s from=%s). "
            "If you see auth errors with Gmail, use an App Password and ensure the account allows SMTP access.",
            host,
            port,
            settings.smtp_use_tls,
            settings.smtp_user,
            to_email,
            from_email,
        )
        if raise_on_error:
            raise
        return False

