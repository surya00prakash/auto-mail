import os
import sys
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText


def load_env_file(file_path: str) -> None:
    if not os.path.exists(file_path):
        return
    with open(file_path, "r", encoding="utf-8") as env_file:
        for line in env_file:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("export "):
                line = line[len("export "):]
            if "=" not in line:
                continue
            key, value = line.split("=", 1)
            key = key.strip()
            value = value.strip().strip('"').strip("'")
            if key and value and key not in os.environ:
                os.environ[key] = value

load_env_file("s.env")
load_env_file(".env")


def get_env(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        sys.exit(
            f"Missing required environment variable: {name}\n"
            "Set it before running the script or add it to s.env/.env. Example in PowerShell:\n"
            f"  $env:{name} = \"<value>\"\n"
        )
    return value

sender = get_env("EMAIL_SENDER")
password = get_env("EMAIL_APP_PASSWORD")

receivers = [
    "sanjinimuniyandi@gmail.com",
    "rishika07r@gmail.com",
    "prasanna123appu@gmail.com",
    "ahamedarif251@gmail.com",
]

template_path = "template.html"
try:
    with open(template_path, "r", encoding="utf-8") as template_file:
        html_content = template_file.read()
except FileNotFoundError:
    sys.exit(f"Template file not found: {template_path}")

try:
    with smtplib.SMTP_SSL("smtp.gmail.com", 465) as server:
        server.login(sender, password)
        for receiver in receivers:
            msg = MIMEMultipart("alternative")
            msg["Subject"] = "You're Invited: Agarm Foundation Hackathon"
            msg["From"] = sender
            msg["To"] = receiver

            # Optional plain-text fallback for clients that don't render HTML
            plain_text = (
                "Agarm Foundation is conducting a Hackathon for Engineering Students "
                "at Rajalakshmi Institute of Technology, Chennai. More details inside."
            )
            msg.attach(MIMEText(plain_text, "plain"))
            msg.attach(MIMEText(html_content, "html"))

            server.sendmail(sender, receiver, msg.as_string())
            print(f"Sent email to {receiver}")

    print("All emails sent successfully")
except smtplib.SMTPAuthenticationError as exc:
    sys.exit(f"Authentication failed: {exc}\nCheck EMAIL_SENDER and EMAIL_APP_PASSWORD.")
except Exception as exc:
    sys.exit(f"Failed to send email: {exc}")