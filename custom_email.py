import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders

# Email account credentials
sender_email = "nathan.jiang.spam@gmail.com"
receiver_email = "nathan.jiang.spam@gmail.com"
password = "jrjt hxme krry pmfg"  # For Gmail, use an App Password

def send_email(
    sender: str,
    app_password: str,
    recipient: str,
    subject: str,
    body: str,
    attachments=None,
    smtp_server="smtp.gmail.com",
    smtp_port=465
):
    if isinstance(recipient, str):
        recipient = [recipient]

    # Create email container
    msg = MIMEMultipart()
    msg['From'] = sender
    msg['To'] = ", ".join(recipient)
    msg['Subject'] = subject
    msg.attach(MIMEText(body, 'plain'))

    # Handle attachments
    if attachments:
        if isinstance(attachments, str):
            attachments = [attachments]  # make it iterable
        for filename in attachments:
            with open(filename, "rb") as f:
                part = MIMEBase("application", "octet-stream")
                part.set_payload(f.read())
            encoders.encode_base64(part)
            part.add_header(
                "Content-Disposition",
                f"attachment; filename={filename}"
            )
            msg.attach(part)

    try:
        with smtplib.SMTP_SSL(smtp_server, smtp_port) as server:
            server.login(sender, app_password)
            server.sendmail(sender, recipient, msg.as_string())
        print("Email sent successfully!")
    except Exception as e:
        print(f"Error: {e}")


