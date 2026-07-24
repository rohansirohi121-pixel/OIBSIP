"""
email_service.py
-----------------
Sends emails via smtplib using a test/dummy account.
Credentials are read from config.json - NEVER hardcode credentials in source.

For Gmail: you must use an "App Password", not your normal password.
Generate one at: https://myaccount.google.com/apppasswords
(requires 2-Step Verification to be enabled on the account)
"""

import smtplib
from email.mime.text import MIMEText


def send_email(sender: str, app_password: str, recipient: str, subject: str, body: str,
                smtp_server: str = "smtp.gmail.com", smtp_port: int = 587) -> str:
    """
    Send an email. Returns a status message describing success or failure.
    """
    if not sender or sender == "your_dummy_account@gmail.com":
        return "Email isn't configured yet. Please add sender credentials to config.json."

    if not recipient:
        return "I need a recipient email address to send this."

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = recipient

    try:
        with smtplib.SMTP(smtp_server, smtp_port, timeout=10) as server:
            server.starttls()
            server.login(sender, app_password)
            server.sendmail(sender, [recipient], msg.as_string())
        return f"Email sent to {recipient}."
    except smtplib.SMTPAuthenticationError:
        return "Email authentication failed. Check your app password in config.json."
    except Exception as e:
        return f"Failed to send email: {e}"
