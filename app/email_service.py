import aiosmtplib

from email.message import EmailMessage

from app.config import EMAIL_ADDRESS, EMAIL_PASSWORD


async def send_invoice(
    receiver_email: str,
    subject: str,
    body: str
):
    message = EmailMessage()

    message["From"] = EMAIL_ADDRESS
    message["To"] = receiver_email
    message["Subject"] = subject

    message.add_alternative(body, subtype="html")

    await aiosmtplib.send(
        message,
        hostname="smtp.gmail.com",
        port=587,
        start_tls=True,
        username=EMAIL_ADDRESS,
        password=EMAIL_PASSWORD,
    )