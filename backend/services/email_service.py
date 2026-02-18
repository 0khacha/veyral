import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from backend.config import settings

class EmailService:
    def __init__(self):
        self.smtp_server = settings.MAIL_SERVER
        self.smtp_port = settings.MAIL_PORT
        self.username = settings.MAIL_USERNAME
        self.password = settings.MAIL_PASSWORD
        self.sender = settings.MAIL_FROM

    def send_verification_email(self, to_email: str, otp: str):
        """Sends a verification email with the OTP."""
        subject = "Verify your account - Vyral Platform"
        html_content = f"""
        <html>
            <body>
                <h2>Verify your email address</h2>
                <p>Your verification code is: <strong>{otp}</strong></p>
                <p>This code will expire in 10 minutes.</p>
                <p>If you did not request this, please ignore this email.</p>
            </body>
        </html>
        """

        message = MIMEMultipart("alternative")
        message["Subject"] = subject
        message["From"] = self.sender
        message["To"] = to_email

        message.attach(MIMEText(html_content, "html"))

        try:
            if settings.DEBUG:
                print(f"============================================")
                print(f"EMAIL SIMULATION to {to_email}: OTP {otp}")
                print(f"============================================")
                # In debug mode, we might not actually send if creds are dummies
                if self.username == "apikey" and self.password == "change-me":
                    return True

            # Connect to server
            if settings.MAIL_SSL_TLS:
                server = smtplib.SMTP_SSL(self.smtp_server, self.smtp_port)
            else:
                server = smtplib.SMTP(self.smtp_server, self.smtp_port)
                if settings.MAIL_STARTTLS:
                    server.starttls()

            if settings.USE_CREDENTIALS:
                server.login(self.username, self.password)
            
            server.sendmail(self.sender, to_email, message.as_string())
            server.quit()
            return True
        except Exception as e:
            print(f"Failed to send email: {e}")
            return False

email_service = EmailService()
