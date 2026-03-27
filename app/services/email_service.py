from __future__ import annotations

import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText


class EmailService:
    def __init__(
        self,
        smtp_host: str,
        smtp_port: int,
        smtp_username: str,
        smtp_password: str,
        email_from: str,
        email_to: str,
        use_ssl: bool = True,
    ) -> None:
        self.smtp_host = smtp_host
        self.smtp_port = smtp_port
        self.smtp_username = smtp_username
        self.smtp_password = smtp_password
        self.email_from = email_from
        self.email_to = email_to
        self.use_ssl = use_ssl

    def send(self, subject: str, html_body: str, text_body: str) -> None:
        if not self.email_to:
            raise ValueError("EMAIL_TO is not configured")
        if not self.email_from:
            raise ValueError("EMAIL_FROM is not configured")
        if not self.smtp_password:
            raise ValueError("Email password is missing (set EMAIL_APP_PASSWORD or SMTP_PASSWORD)")

        message = MIMEMultipart("alternative")
        message["Subject"] = subject
        message["From"] = self.email_from
        message["To"] = self.email_to

        message.attach(MIMEText(text_body, "plain", "utf-8"))
        message.attach(MIMEText(html_body, "html", "utf-8"))

        if self.use_ssl:
            with smtplib.SMTP_SSL(self.smtp_host, self.smtp_port) as server:
                if self.smtp_username and self.smtp_password:
                    server.login(self.smtp_username, self.smtp_password)
                server.sendmail(self.email_from, [self.email_to], message.as_string())
            return

        with smtplib.SMTP(self.smtp_host, self.smtp_port) as server:
            server.starttls()
            if self.smtp_username and self.smtp_password:
                server.login(self.smtp_username, self.smtp_password)
            server.sendmail(self.email_from, [self.email_to], message.as_string())
