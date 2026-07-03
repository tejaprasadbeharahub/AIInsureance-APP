"""Python email delivery service using Resend SDK."""
import logging
import resend

logger = logging.getLogger(__name__)


class EmailService:
    """Handles outbound email delivery via Resend Python SDK.

    No SMTP configuration required — only a Resend API key and a verified
    sender address are needed.

    Sign up free at https://resend.com (3 000 emails/month on free tier).
    """

    def __init__(self, settings):
        """Initialise service with application settings."""
        self.api_key = (settings.RESEND_API_KEY or "").strip()
        self.from_email = (settings.RESEND_FROM_EMAIL or "").strip()
        if self.api_key:
            resend.api_key = self.api_key

    @property
    def is_configured(self) -> bool:
        """Return True when API key and sender address are present."""
        return bool(self.api_key and self.from_email)

    def send(self, to: str, subject: str, body: str) -> bool:
        """Send a plain-text email via Resend and return True on success.

        Args:
            to: Recipient email address.
            subject: Email subject line.
            body: Plain-text email body.

        Returns:
            True if the email was accepted by Resend, False otherwise.
        """
        if not self.is_configured:
            logger.warning(
                "Resend email service not configured — "
                "set RESEND_API_KEY and RESEND_FROM_EMAIL in .env. "
                "Email not sent."
            )
            return False

        if not to or not body:
            logger.warning("send() called with empty recipient or body — skipped.")
            return False

        try:
            params: resend.Emails.SendParams = {
                "from": self.from_email,
                "to": [to],
                "subject": subject,
                "text": body,
            }
            email = resend.Emails.send(params)
            logger.info(f"Email sent via Resend to {to} — id={email.get('id')}")
            return True
        except Exception as exc:
            logger.error(f"Resend email delivery failed for {to}: {exc}")
            return False

