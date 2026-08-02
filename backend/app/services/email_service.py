"""
SMTP email delivery for verification, password reset, and notification emails.
In development (DEBUG=True) emails are logged instead of sent, so the flow
can be tested without real SMTP credentials.
"""
import logging
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

from app.core.config import settings

logger = logging.getLogger(__name__)


class EmailService:
    def _send(self, to_email: str, subject: str, html_body: str) -> None:
        if settings.DEBUG or not settings.SMTP_USER:
            logger.info("=== [DEV MODE] Email not sent, logged instead ===")
            logger.info("To: %s | Subject: %s\n%s", to_email, subject, html_body)
            return

        message = MIMEMultipart("alternative")
        message["Subject"] = subject
        message["From"] = f"{settings.SMTP_FROM_NAME} <{settings.SMTP_FROM_EMAIL}>"
        message["To"] = to_email
        message.attach(MIMEText(html_body, "html"))

        with smtplib.SMTP(settings.SMTP_HOST, settings.SMTP_PORT) as server:
            if settings.SMTP_TLS:
                server.starttls()
            server.login(settings.SMTP_USER, settings.SMTP_PASSWORD)
            server.sendmail(settings.SMTP_FROM_EMAIL, to_email, message.as_string())

    def send_verification_email(self, to_email: str, name: str, token: str) -> None:
        link = f"{settings.FRONTEND_URL}verify-email?token={token}"
        body = f"""
        <h2>Welcome to {settings.PROJECT_NAME}, {name}!</h2>
        <p>Please verify your email address to activate your account:</p>
        <p><a href="{link}">Verify Email</a></p>
        <p>This link expires in {settings.EMAIL_VERIFICATION_TOKEN_EXPIRE_HOURS} hours.</p>
        """
        self._send(to_email, f"Verify your {settings.PROJECT_NAME} account", body)

    def send_password_reset_email(self, to_email: str, name: str, token: str) -> None:
        link = f"{settings.FRONTEND_URL}reset-password?token={token}"
        body = f"""
        <h2>Password reset requested</h2>
        <p>Hi {name}, click below to reset your password:</p>
        <p><a href="{link}">Reset Password</a></p>
        <p>This link expires in {settings.PASSWORD_RESET_TOKEN_EXPIRE_MINUTES} minutes. If you didn't request this, ignore this email.</p>
        """
        self._send(to_email, f"Reset your {settings.PROJECT_NAME} password", body)

    def send_meeting_ready_email(self, to_email: str, name: str, meeting_title: str, meeting_id: str) -> None:
        link = f"{settings.FRONTEND_URL}meetings/{meeting_id}"
        body = f"""
        <h2>Your meeting is ready</h2>
        <p>Hi {name}, the transcript and summary for <strong>{meeting_title}</strong> are ready.</p>
        <p><a href="{link}">View Meeting</a></p>
        """
        self._send(to_email, f"'{meeting_title}' is ready to view", body)

    def send_follow_up_email(self, to_email: str, subject: str, body_text: str) -> None:
        html_body = body_text.replace("\n", "<br>")
        self._send(to_email, subject, html_body)

    def send_task_reminder_email(self, to_email: str, name: str, task_title: str, deadline: str, overdue: bool) -> None:
        status_text = "is overdue" if overdue else "is due soon"
        body = f"""
        <h2>Task reminder</h2>
        <p>Hi {name}, your task <strong>{task_title}</strong> {status_text} (deadline: {deadline}).</p>
        """
        self._send(to_email, f"Reminder: {task_title} {status_text}", body)
